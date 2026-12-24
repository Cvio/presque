"""Take the "before" photo: say what is missing, and take it when everything is right."""

from collections import deque
from dataclasses import dataclass

import cv2
import numpy as np

from presque.steady import LEFT, RIGHT, ShiverMeter

FOREHEAD, CHIN = 10, 152
LIPS = (13, 14, 61, 291)  # The upper and the lower one, and the two corners.
EYES = ((159, 145, 33, 133), (386, 374, 263, 362))  # The same, for each eye.
OUTLINE = [
    10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377,
    152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109,
]  # fmt: skip


@dataclass(frozen=True)
class Look:
    """What we measure in one picture."""

    sideways: float  # Degrees. The same for the next two.
    up: float
    tilted: float
    size: float  # The width of the face, as a share of the width of the picture.
    off_center: float  # As a share of the width of the picture.
    eyes: float  # How far open, as a share of the eye's width. The more closed one.
    mouth: float  # The same for the mouth.
    light: float  # The skin's brightness, from 0 to 255.
    burned: float  # The share of the skin that is so bright that nothing is left of it.
    uneven: float  # The brighter half of the face, divided by the darker one.


def _open(points: np.ndarray, places: tuple[int, int, int, int]) -> float:
    top, bottom, one, other = points[list(places), :2]
    return float(np.linalg.norm(top - bottom) / max(np.linalg.norm(one - other), 1.0))


def look_at(picture: np.ndarray, points: np.ndarray, angles: tuple[float, float, float]) -> Look:
    """Measure one picture."""
    height, width = picture.shape[:2]
    flat = points[:, :2]
    gray = cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY)
    skin = np.zeros((height, width), np.uint8)
    cv2.fillPoly(skin, [np.rint(flat[OUTLINE]).astype(np.int32)], 1)
    down, right = np.nonzero(skin)
    bright = gray[down, right].astype(np.float32)
    if not len(bright):  # The face is outside of the picture.
        return Look(*angles, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0)
    # On which side of the line from the forehead to the chin?
    top, line = flat[FOREHEAD], flat[CHIN] - flat[FOREHEAD]
    side = (right - top[0]) * line[1] - (down - top[1]) * line[0] > 0
    halves = [float(bright[half].mean()) if half.any() else 1.0 for half in (side, ~side)]
    return Look(
        *angles,
        size=float(np.linalg.norm(flat[RIGHT] - flat[LEFT]) / width),
        off_center=float(np.linalg.norm(flat[OUTLINE].mean(axis=0) - (width / 2, height / 2)))
        / width,
        eyes=min(_open(points, eye) for eye in EYES),
        mouth=_open(points, LIPS),
        light=float(bright.mean()),
        burned=float((bright >= 250).mean()),
        uneven=max(halves) / max(min(halves), 1.0),
    )


# What must be right, in the order in which we ask for it: a short name, the test, and what
# to do if it isn't right.
CHECKS = (
    # The light comes first. It ruins a photo, and the other problems must not hide it.
    ("enough light", lambda x: x.light >= 70, "More light, please. Best from the front."),
    ("not too bright", lambda x: x.burned <= 0.06, "Too bright. Turn a lamp down, or away."),
    ("even light", lambda x: x.uneven <= 1.4, "One side is dark. Turn to the light."),
    # Not larger than in a call. The live face has no more detail than that either.
    ("close enough", lambda x: x.size >= 0.11, "Come a little closer"),
    ("not too close", lambda x: x.size <= 0.42, "Go back a little"),
    ("in the middle", lambda x: x.off_center <= 0.14, "Move to the middle of the picture"),
    ("looking ahead", lambda x: abs(x.sideways) <= 7, "Look straight into the camera"),
    ("head level", lambda x: abs(x.up) <= 14, "Lift or lower your chin a little"),
    ("not tilted", lambda x: abs(x.tilted) <= 6, "Hold your head straight up"),
    ("eyes open", lambda x: x.eyes >= 0.15, "Open your eyes"),
    ("mouth closed", lambda x: x.mouth <= 0.08, "Close your mouth, and relax"),
)


@dataclass(frozen=True)
class Answer:
    """What to show now. photo is there only once, when it is taken."""

    words: str
    right: dict[str, bool]
    photo: np.ndarray | None = None


class Photographer:
    """Waits until everything is right for a moment, counts down, and takes the photo.

    Give it every picture, in order, with the time in seconds.
    """

    COUNT = 3.0
    PATIENCE = 0.3  # A blink doesn't start the countdown again.
    CALM = 2.5  # Pixels from one picture to the next.

    def __init__(self) -> None:
        self._start: float | None = None
        self._last_good = 0.0
        self._best: deque[tuple[float, float, np.ndarray]] = deque(maxlen=20)
        self._moving = ShiverMeter(8)

    def __call__(
        self,
        picture: np.ndarray,
        points: np.ndarray | None,
        angles: tuple[float, float, float] | None,
        now: float,
    ) -> Answer:
        moving = self._moving(points)
        if points is None:
            self._start = None
            return Answer("I can't see a face", {name: False for name, _, _ in CHECKS})
        look = look_at(picture, points, angles)
        right = {name: bool(test(look)) for name, test, _ in CHECKS}
        problem = next((say for name, _, say in CHECKS if not right[name]), None)
        if problem is None and (moving is None or moving > self.CALM):
            problem = "Hold still"
        if problem is None:
            self._last_good = now
            self._start = now if self._start is None else self._start
            self._best.append((now, _sharpness(picture, points), picture.copy()))
        elif self._start is None or now - self._last_good > self.PATIENCE:
            self._start = None
            self._best.clear()
            return Answer(problem, right)
        left = self.COUNT - (now - self._start)
        if left > 0 or problem is not None:
            return Answer(f"Good! Hold still ... {max(1, int(np.ceil(left)))}", right)
        # The sharpest one of the last moment. All of them were good.
        photo = max(self._best, key=lambda each: each[1])[2]
        self._start = None
        self._best.clear()
        return Answer("Done", right, photo)


def _sharpness(picture: np.ndarray, points: np.ndarray) -> float:
    height, width = picture.shape[:2]
    left, top = np.clip(points[:, :2].min(axis=0), 0, (width - 2, height - 2)).astype(int)
    right, bottom = np.clip(points[:, :2].max(axis=0), (left + 1, top + 1), (width, height))
    face = cv2.cvtColor(picture[top : int(bottom) + 1, left : int(right) + 1], cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(face, cv2.CV_64F).var())
