"""Take your "before" photo. The program tells you what to do, and presses the button.

    uv run python tools/take_photo.py

The photo goes into the folder `photos` on this PC, and nowhere else. Git ignores it.
"""

import argparse
import sys
import time
from collections.abc import Callable
from pathlib import Path

import cv2
import numpy as np

from find_camera import find_camera, quiet
from presque import FaceFinder, Photographer

ROOT = Path(__file__).resolve().parents[1]
PHOTOS = ROOT / "photos"
WINDOW = "Presque: your photo"
GREEN, YELLOW, WHITE = (120, 255, 120), (80, 220, 255), (255, 255, 255)

Show = Callable[[np.ndarray], str]  # Shows a picture, and returns the key that was pressed.


def write(picture: np.ndarray, text: str, row: float, size: float = 0.7, color=WHITE) -> None:
    """Write on a picture, with a dark edge, so that it can be read anywhere."""
    place = (20, round(40 * row))
    for ink, thick in (((0, 0, 0), 5), (color, 2)):
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(picture, text, place, font, size, ink, thick, cv2.LINE_AA)


def coach(
    read: Callable[[], tuple[bool, np.ndarray]],
    show: Show,
    finder: FaceFinder,
    clock: Callable[[], float] = time.monotonic,
) -> np.ndarray | None:
    """Help until there is a photo. Return it, or None if the person stopped."""
    photographer = Photographer()
    while True:
        ok, picture = read()
        if not ok:
            return None
        answer = photographer(picture, *finder.find_with_angles(picture), clock())
        if answer.photo is not None:
            return answer.photo
        # Like a mirror. The photo itself is not turned round.
        shown = cv2.flip(picture, 1)
        good = answer.words.startswith("Good")
        write(shown, answer.words, 1.2, 1.2, GREEN if good else YELLOW)
        for row, (name, right) in enumerate(answer.right.items()):
            write(shown, f"{'ok' if right else '--'}  {name}", 2.5 + 0.7 * row, 0.6,
                  GREEN if right else WHITE)  # fmt: skip
        write(shown, "space: take it now    q: stop", shown.shape[0] / 40 - 0.6, 0.6)
        key = show(shown)
        if key == "q":
            return None
        if key == " ":
            return picture


def ask_to_keep(photo: np.ndarray, show: Show) -> str:
    """Show the photo. Return "keep", "again", or "stop"."""
    shown = cv2.flip(photo, 1)
    write(shown, "Is this one good?", 1.2, 1.2, GREEN)
    write(shown, "Enter: keep it    r: take another    q: stop", 2.2)
    while True:
        answer = {"\r": "keep", "\n": "keep", "r": "again", "q": "stop"}.get(show(shown))
        if answer:
            return answer


def save(photo: np.ndarray, folder: Path = PHOTOS) -> Path:
    """Save it as before.png. An older one gets another name, so nothing is lost."""
    folder.mkdir(exist_ok=True)
    file = folder / "before.png"
    if file.exists():
        number = 1
        while (old := folder / f"before_old_{number}.png").exists():
            number += 1
        file.rename(old)
    file.write_bytes(cv2.imencode(".png", photo)[1].tobytes())
    return file


def show_in_window(picture: np.ndarray) -> str:
    cv2.imshow(WINDOW, picture)
    key = cv2.waitKey(1) & 0xFF
    if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
        return "q"  # Closed with the mouse.
    return chr(key) if key != 0xFF else ""


def main() -> None:
    parser = argparse.ArgumentParser(description="Take your photo, with help.")
    parser.add_argument(
        "--camera", type=int, help="its number, such as 0 (default: the first one that works)"
    )
    options = parser.parse_args()
    print("Before you start: take off your headset, your glasses, and your hat.")
    print("Starting. This takes a few seconds ...")
    answer, photo = "again", None
    with quiet():
        try:
            finder = FaceFinder(ROOT / "models" / "face_landmarker.task")
            camera, number = find_camera(options.camera)
        except OSError as error:
            sys.exit(f"\n{error}")
        try:
            print(f"Ready, with camera {number}. Look at the window, and do what it says.")
            while answer == "again":
                photo = coach(camera.read, show_in_window, finder)
                answer = "stop" if photo is None else ask_to_keep(photo, show_in_window)
        finally:
            camera.release()
            cv2.destroyAllWindows()
            finder.close()
    if answer == "keep":
        print(f"Saved: {save(photo)}")
        print("It is only on this PC. Delete the file whenever you like.")
    else:
        print("Stopped. No photo was saved.")


if __name__ == "__main__":
    main()
