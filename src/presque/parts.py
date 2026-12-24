"""Which spots of the picture are face, hair, or something else, such as clothes?

The points say where the jaw is, but not where a beard ends. A black sweater looks just like
a black beard to them. So a second model colors in the picture: face with its beard, hair,
neck, clothes, and so on.

It is too slow for every picture. So `LiveParts` runs it in the background, and the last
answer moves along with the face until the next one is there.
"""

import threading
import time
from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

MODEL = Path("models") / "selfie_multiclass.tflite"
SIZE = 256  # The model sees a picture of 256 x 256.
HAIR, FACE = 1, 3  # The numbers of the parts, in the model's own list.


@dataclass(frozen=True)
class Parts:
    """One answer of the model, and where the face was at that moment."""

    face: np.ndarray  # From 0 to 1, for each spot of the small picture.
    hair: np.ndarray
    points: np.ndarray  # The points of the face, in the small picture.

    def found_the_face(self) -> bool:
        """False if this answer can't be right, because most of the face isn't in it."""
        x, y = np.clip(np.rint(self.points), 0, SIZE - 1).astype(int).T
        return float((self.face[y, x] > 127).mean()) > 0.6

    def layer(self, name: str, points: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
        """Put the answer where the face is now.

        name: "face" or "hair". points: the face now, in the picture that you want to fill.
        shape: the height and the width of that picture.
        """
        # The move, turn, and stretch that brings the old points closest to the new ones.
        old = np.hstack([self.points, np.ones((len(self.points), 1), np.float32)])
        move = np.linalg.lstsq(old, points[:, :2], rcond=None)[0].T
        layer = cv2.warpAffine(getattr(self, name), move, shape[::-1], flags=cv2.INTER_LINEAR)
        return layer.astype(np.float32) / 255


class PartFinder:
    """Colors in one picture. Use it with `with`."""

    def __init__(self, model: Path = MODEL) -> None:
        if not model.is_file():
            raise FileNotFoundError(
                f"{model} isn't there. Get it with: uv run python tools/fetch_model.py"
            )
        options = vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_buffer=model.read_bytes()),
            output_confidence_masks=True,
        )
        self._finder = vision.ImageSegmenter.create_from_options(options)

    def find(self, picture: np.ndarray, points: np.ndarray) -> Parts:
        """points: from FaceFinder, for the same picture."""
        flat = points[:, :2]
        low, high = flat.min(axis=0), flat.max(axis=0)
        # A square with the whole head in it, also where it goes over the picture's edge.
        size = max(float((high - low).max()) * 2.0, 16.0)
        corner = (low + high) / 2 - size / 2
        scale = SIZE / size
        move = np.array([[scale, 0, -corner[0] * scale], [0, scale, -corner[1] * scale]])
        small = cv2.warpAffine(
            picture, move, (SIZE, SIZE), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE
        )
        image = mediapipe.Image(
            image_format=mediapipe.ImageFormat.SRGB, data=cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        )
        masks = self._finder.segment(image).confidence_masks

        def part(number: int) -> np.ndarray:
            return (255 * np.squeeze(masks[number].numpy_view())).astype(np.uint8)

        inside = ((flat - corner) * scale).astype(np.float32)
        return Parts(part(FACE), part(HAIR), inside)

    def close(self) -> None:
        self._finder.close()

    def __enter__(self) -> "PartFinder":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


class LiveParts:
    """Runs a PartFinder in the background. Use it with `with`.

    Give it every picture. It takes the newest one whenever it is free.
    """

    PAUSE = 0.06  # Seconds, so that the rest of the PC gets its turn too.

    def __init__(self, finder: PartFinder) -> None:
        self._finder = finder
        self._waiting: tuple[np.ndarray, np.ndarray] | None = None
        self._news = threading.Condition()
        self._going = True
        self._latest: Parts | None = None
        self._thread = threading.Thread(target=self._work, daemon=True)

    def __call__(self, picture: np.ndarray, points: np.ndarray | None) -> Parts | None:
        """Hand in a picture, and get the last answer. It never waits.

        None means that there is no answer yet, or no face.
        """
        with self._news:
            if points is None:
                self._waiting = self._latest = None
                return None
            self._waiting = (picture, points)
            self._news.notify()
            return self._latest

    def _work(self) -> None:
        while True:
            with self._news:
                self._news.wait_for(lambda: self._waiting is not None or not self._going)
                if not self._going:
                    return
                picture, points = self._waiting
                self._waiting = None
            answer = self._finder.find(picture, points)
            with self._news:
                self._latest = answer
            time.sleep(self.PAUSE)

    def __enter__(self) -> "LiveParts":
        self._thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        with self._news:
            self._going = False
            self._news.notify()
        self._thread.join()
