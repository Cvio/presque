"""Which spots are face or hair: the model, and the way its answer follows the face."""

import threading
import time
from pathlib import Path

import numpy as np
import pytest
from drawn_face import drawn_face

from presque import FaceFinder, LiveParts, PartFinder
from presque.parts import SIZE, Parts


@pytest.fixture(scope="module")
def points():
    with FaceFinder() as finder:
        return finder.find(drawn_face())


def test_the_real_model_answers_in_the_right_form(points):
    with PartFinder() as finder:
        parts = finder.find(drawn_face(), points)
        # A face that goes over the edge of the picture is fine too.
        finder.find(drawn_face(), points + np.array([600, 300, 0], np.float32))
    for layer in (parts.face, parts.hair):
        assert layer.shape == (SIZE, SIZE) and layer.dtype == np.uint8
    assert parts.points.min() > 0 and parts.points.max() < SIZE


def answer(points) -> Parts:
    """An answer with one bright square around the nose."""
    small = np.zeros((SIZE, SIZE), np.uint8)
    inside = (points[:, :2] - (360, 100)) * (SIZE / 560)
    x, y = np.rint(inside[1]).astype(int)
    small[y - 10 : y + 11, x - 10 : x + 11] = 255
    return Parts(small, small, inside.astype(np.float32))


def middle(layer) -> np.ndarray:
    down, right = np.nonzero(layer > 0.5)
    return np.array([right.mean(), down.mean()])


def test_an_old_answer_follows_the_face(points):
    parts = answer(points)
    turn = np.radians(20)
    turned = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]], np.float32)
    center = points[:, :2].mean(axis=0)
    for moved in (
        points[:, :2],
        points[:, :2] + (120, -40),
        (points[:, :2] - center) * 0.6 + center,
        (points[:, :2] - center) @ turned.T + center,
    ):
        layer = parts.layer("face", moved, (720, 1280))
        assert layer.shape == (720, 1280) and 0 <= layer.min() and layer.max() <= 1
        assert np.abs(middle(layer) - moved[1]).max() < 3


class SlowFinder:
    """Notes which pictures it got, and needs a while for each."""

    def __init__(self, points):
        self.seen, self.points, self.free = [], points, threading.Event()

    def find(self, picture, points):
        self.seen.append(picture)
        self.free.wait(5)
        return f"answer to {picture}"


def test_live_parts_never_waits_and_takes_the_newest_picture(points):
    slow = SlowFinder(points)
    with LiveParts(slow) as parts:
        assert parts("picture 0", points) is None
        while not slow.seen:
            time.sleep(0.001)
        start = time.perf_counter()
        for number in range(1, 50):
            assert parts(f"picture {number}", points) is None
        assert time.perf_counter() - start < 0.1
        slow.free.set()
        end = time.monotonic() + 5
        while len(slow.seen) < 2 and time.monotonic() < end:
            time.sleep(0.001)
        assert slow.seen == ["picture 0", "picture 49"]


def test_without_a_face_the_old_answer_is_forgotten(points):
    slow = SlowFinder(points)
    slow.free.set()
    with LiveParts(slow) as parts:
        end = time.monotonic() + 5
        while parts("a", points) is None and time.monotonic() < end:
            time.sleep(0.005)
        assert parts("a", points) is not None
        assert parts("b", None) is None


def test_a_missing_model_says_what_to_do():
    with pytest.raises(FileNotFoundError, match="fetch_model"):
        PartFinder(Path("not_here.tflite"))
