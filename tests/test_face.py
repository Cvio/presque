"""The points must be on the face, and must move with it."""

import time
from pathlib import Path

import numpy as np
import pytest
from drawn_face import drawn_face

from presque import FaceFinder, draw_mask

NOSE, CHIN, LEFT_EYE, RIGHT_EYE = 1, 152, 263, 33


@pytest.fixture
def finder():
    with FaceFinder() as found:
        yield found


def test_the_points_are_on_the_right_parts(finder):
    points = finder.find(drawn_face(), 0)
    assert points.shape == (478, 3)
    assert abs(points[NOSE][:2] - (640, 390)).max() < 40
    assert points[RIGHT_EYE][0] < points[NOSE][0] < points[LEFT_EYE][0]
    assert points[CHIN][1] > points[NOSE][1] + 80


def test_the_points_move_with_the_face(finder):
    first = finder.find(drawn_face(), 0)
    for step in range(1, 21):
        points = finder.find(drawn_face(right=5 * step, down=2 * step), 33 * step)
    moved = np.median(points - first, axis=0)[:2]
    assert abs(moved - (100, 40)).max() < 6


def test_the_points_dont_shake_when_nothing_moves(finder):
    random = np.random.default_rng(0)
    seen = []
    for number in range(40):
        noise = random.normal(0, 4, (720, 1280, 3))  # Like a camera in a normal room.
        picture = np.clip(drawn_face() + noise, 0, 255).astype(np.uint8)
        seen.append(finder.find(picture, 33 * number))
    shake = np.std(seen[10:], axis=0)[:, :2].mean()
    print(f"shake: {shake:.2f} pixels")
    assert shake < 1.0


def test_no_face_gives_none(finder):
    assert finder.find(np.full((720, 1280, 3), 128, np.uint8), 0) is None


def test_a_time_that_stands_still_does_no_harm(finder):
    assert finder.find(drawn_face(), 5) is not None
    assert finder.find(drawn_face(), 5) is not None


def test_a_missing_model_says_what_to_do():
    with pytest.raises(FileNotFoundError, match="fetch_model"):
        FaceFinder(Path("not_here.task"))


def test_the_mask_is_drawn_on_the_face_and_leaves_the_original_alone(finder):
    picture = drawn_face()
    before = picture.copy()
    drawn = draw_mask(picture, finder.find(picture, 0))
    changed = np.argwhere((drawn != picture).any(axis=2))
    assert (picture == before).all()
    assert len(changed) > 1000
    assert changed.min(axis=0)[1] > 440 and changed.max(axis=0)[1] < 840


def test_it_is_fast_enough_for_live_video(finder):
    times = []
    for number in range(40):
        start = time.perf_counter()
        draw_mask(drawn_face(), finder.find(drawn_face(right=number), 33 * number))
        times.append(1000 * (time.perf_counter() - start))
    print(f"{np.median(times):.0f} ms for each picture, drawing the test face included")
    assert np.median(times) < 33
