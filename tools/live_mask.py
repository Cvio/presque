"""See a simple mask follow your face, live. Nothing is saved.

    uv run python tools/live_mask.py

Press q in the window to stop, and s to turn the calming off and on.
"""

import argparse
import sys
import time
from collections.abc import Callable
from pathlib import Path

import cv2
import numpy as np

from find_camera import find_camera, quiet
from presque import FaceFinder, ShiverMeter, Steady, draw_mask

ROOT = Path(__file__).resolve().parents[1]
WINDOW = "Presque: q stops, s turns the calming off and on"
calming = True  # The key s changes this.
shiver: list[float | None] = [None, None]  # Before the calming, and after it.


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
    going, steady = True, Steady()
    before, after = ShiverMeter(), ShiverMeter()
    while going:
        ok, picture = read()
        if not ok:
            break
        start = time.perf_counter()
        now = round(1000 * start)
        points = finder.find(picture)
        calm = steady(points, now)
        shiver[:] = before(points), after(calm)
        points = calm if calming else points
        if points is not None:
            picture = draw_mask(picture, points)
            faces += 1
        busy += time.perf_counter() - start
        pictures += 1
        # Like a mirror, because that is how people know their own face.
        going = show(cv2.flip(picture, 1))
    return pictures, faces, 1000 * busy / max(pictures, 1)


def show_in_window(picture: np.ndarray) -> bool:
    global calming
    words = [f"calming {'ON' if calming else 'OFF'}"]
    if None not in shiver:
        words.append(f"shiver: {shiver[0]:.1f} without calming, {shiver[1]:.1f} with it")
    for row, text in enumerate(words, start=1):
        for color, thick in (((0, 0, 0), 5), ((255, 255, 255), 2)):  # A dark edge, to read it.
            place, font = (20, 40 * row), cv2.FONT_HERSHEY_SIMPLEX
            cv2.putText(picture, text, place, font, 1, color, thick, cv2.LINE_AA)
    cv2.imshow(WINDOW, picture)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        return False
    if key == ord("s"):
        calming = not calming
    # This also ends when somebody closes the window with the mouse.
    return cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) >= 1


def main() -> None:
    parser = argparse.ArgumentParser(description="See a simple mask follow your face, live.")
    parser.add_argument(
        "--camera", type=int, help="its number, such as 0 (default: the first one that works)"
    )
    options = parser.parse_args()
    print("Starting. This takes a few seconds ...")
    with quiet():
        try:
            finder = FaceFinder(ROOT / "models" / "face_landmarker.task")
            camera, number = find_camera(options.camera)
        except OSError as error:
            sys.exit(f"\n{error}")
        try:
            print(f"Ready, with camera {number}. Click on the window, and press q to stop.")
            pictures, faces, ms = run(camera.read, show_in_window, finder)
        finally:
            camera.release()
            cv2.destroyAllWindows()
            finder.close()
    print(f"{pictures} pictures, a face in {faces} of them, {ms:.0f} ms for each.")


if __name__ == "__main__":
    main()
