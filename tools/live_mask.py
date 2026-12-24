"""See a simple mask follow your face, live. Nothing is saved.

    uv run python tools/live_mask.py

Press q in the window to stop.
"""

import argparse
import time
from collections.abc import Callable
from pathlib import Path

import cv2
import numpy as np

from presque import FaceFinder, draw_mask

ROOT = Path(__file__).resolve().parents[1]
WINDOW = "Presque: press q to stop"


def run(
    read: Callable[[], tuple[bool, np.ndarray]],
    show: Callable[[np.ndarray], bool],
    finder: FaceFinder,
) -> tuple[int, int, float]:
    """Show pictures until `show` returns False.

    Returns how many pictures there were, how many had a face, and the ms for each one.
    """
    pictures = faces = 0
    busy = 0.0
    going = True
    while going:
        ok, picture = read()
        if not ok:
            break
        start = time.perf_counter()
        points = finder.find(picture, round(1000 * start))
        if points is not None:
            picture = draw_mask(picture, points)
            faces += 1
        busy += time.perf_counter() - start
        pictures += 1
        # Like a mirror, because that is how people know their own face.
        going = show(cv2.flip(picture, 1))
    return pictures, faces, 1000 * busy / max(pictures, 1)


def show_in_window(picture: np.ndarray) -> bool:
    cv2.imshow(WINDOW, picture)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        return False
    # This also ends when somebody closes the window with the mouse.
    return cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) >= 1


def main() -> None:
    parser = argparse.ArgumentParser(description="See a simple mask follow your face, live.")
    parser.add_argument("--camera", type=int, default=0, help="0 is the first camera, 1 the next")
    options = parser.parse_args()
    try:
        finder = FaceFinder(ROOT / "models" / "face_landmarker.task")
    except FileNotFoundError as error:
        parser.error(str(error))
    camera = cv2.VideoCapture(options.camera)
    if not camera.isOpened():
        parser.error(f"camera {options.camera} doesn't open. Does another program use it?")
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    print("The window is open. Click on it, and press q to stop.")
    try:
        with finder:
            pictures, faces, ms = run(camera.read, show_in_window, finder)
    finally:
        camera.release()
        cv2.destroyAllWindows()
    print(f"{pictures} pictures, a face in {faces} of them, {ms:.0f} ms for each.")


if __name__ == "__main__":
    main()
