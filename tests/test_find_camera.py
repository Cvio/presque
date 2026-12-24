"""Finding a camera, with fake cameras."""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from drawn_face import drawn_face

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.append(str(TOOLS))
from find_camera import find_camera  # noqa: E402


class Camera:
    def __init__(self, kind):
        self.kind, self.released, self.count = kind, False, 0

    def isOpened(self):
        return self.kind != "missing"

    def set(self, *_):
        pass

    def read(self):
        self.count += 1
        light = self.kind == "good" or (self.kind == "slow" and self.count > 2)
        if self.kind == "busy":
            return False, None
        return True, drawn_face() if light else np.full((720, 1280, 3), 2, np.uint8)

    def release(self):
        self.released = True


def find(*kinds, wanted=None):
    cameras = [Camera(kind) for kind in (*kinds, *["missing"] * 4)]
    return cameras, lambda: find_camera(wanted, cameras.__getitem__, wait=0.2)


def test_it_skips_a_busy_and_a_dark_camera_and_lets_them_go():
    cameras, look = find("busy", "dark", "good")
    assert look()[1] == 2
    assert [c.released for c in cameras[:3]] == [True, True, False]


def test_a_camera_that_starts_dark_gets_a_moment():
    assert find("slow")[1]()[1] == 0


def test_it_says_what_is_wrong_with_each_camera():
    with pytest.raises(OSError) as error:
        find("busy", "dark")[1]()
    assert "Camera 0 gives no picture" in str(error.value)
    assert "Camera 1 is almost black" in str(error.value)
    assert "Camera 2" not in str(error.value)


def test_a_dark_camera_is_fine_if_you_ask_for_it():
    assert find("good", "dark", wanted=1)[1]()[1] == 1


def test_no_camera_at_all():
    with pytest.raises(OSError, match="None was found"):
        find()[1]()


def test_quiet_hides_the_notes_and_then_stops_hiding():
    code = (
        "import os, find_camera\n"
        "with find_camera.quiet(): os.write(2, b'note')\n"
        "os.write(2, b'error')"
    )
    done = subprocess.run([sys.executable, "-c", code], cwd=TOOLS, capture_output=True)
    assert done.stderr == b"error"
