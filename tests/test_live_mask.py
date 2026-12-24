"""The live window, without a camera and without a window."""

import sys
from pathlib import Path

import numpy as np
from drawn_face import drawn_face

from presque import FaceFinder

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import live_mask  # noqa: E402


def test_it_counts_faces_and_stops_when_asked():
    pictures = [drawn_face(), np.zeros((720, 1280, 3), np.uint8), drawn_face()]
    waiting, shown = iter([*pictures, drawn_face()]), []

    def show(picture):
        shown.append(picture)
        return len(shown) < 3

    with FaceFinder() as finder:
        count, faces, ms = live_mask.run(lambda: (True, next(waiting)), show, finder)
    assert (count, len(shown)) == (3, 3)
    assert 1 <= faces <= 2 and ms > 0
    assert (shown[1] == 0).all()  # Without a face, the picture stays as it is.


def test_it_stops_when_the_camera_stops():
    with FaceFinder() as finder:
        assert live_mask.run(lambda: (False, None), lambda _: True, finder)[0] == 0
