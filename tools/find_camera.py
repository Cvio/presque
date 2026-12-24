"""Find a camera that really gives a picture, and say plainly what is wrong if none does."""

import contextlib
import os
import time
from collections.abc import Callable, Iterator

import cv2

DARK = 12  # Of 255. A closed laptop's camera gives about 2.
WAIT = 3.0  # Seconds. Some cameras need a moment to wake up.
MOST_CAMERAS = 4

WHY = {
    "missing": "isn't there",
    "busy": "gives no picture. Another app probably uses it, such as a video call. "
    "Close that app completely.",
    "dark": "is almost black. Is the laptop closed, or something in front of the camera?",
}


def check(camera, wait: float = WAIT) -> str:
    """Return "good", "missing", "busy", or "dark"."""
    if not camera.isOpened():
        return "missing"
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    answer, end = "busy", time.monotonic() + wait
    while time.monotonic() < end:
        ok, picture = camera.read()
        if ok and picture.mean() > DARK:
            return "good"
        if ok:
            answer = "dark"  # Many cameras start dark, so look again.
        time.sleep(0.02)
    return answer


def find_camera(
    wanted: int | None = None, connect: Callable = cv2.VideoCapture, wait: float = WAIT
):
    """Return the first camera with a real picture, and its number.

    wanted: only try this one. A dark picture is then fine, because you asked for it.
    Raises OSError, with one line for each camera, if none works.
    """
    problems = []
    for number in range(MOST_CAMERAS) if wanted is None else [wanted]:
        camera = connect(number)
        state = check(camera, wait)
        if state == "good" or (state == "dark" and wanted is not None):
            return camera, number
        camera.release()
        if state != "missing" or wanted is not None:
            problems.append(f"  Camera {number} {WHY[state]}")
    raise OSError("No camera works right now.\n" + "\n".join(problems or ["  None was found."]))


@contextlib.contextmanager
def quiet() -> Iterator[None]:
    """Hide the notes that the face finder writes. Real errors still come through."""
    kept, nowhere = os.dup(2), os.open(os.devnull, os.O_WRONLY)
    os.dup2(nowhere, 2)
    try:
        yield
    finally:
        os.dup2(kept, 2)
        os.close(kept)
        os.close(nowhere)
