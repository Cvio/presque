"""The photographer: what it asks for, and when it takes the photo."""

import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from drawn_face import drawn_face

from presque import FaceFinder
from presque.photo import CHECKS, EYES, LIPS, Photographer, look_at

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import take_photo  # noqa: E402

AHEAD = (0.0, 0.0, 0.0)


@pytest.fixture(scope="module")
def finder():
    with FaceFinder() as found:
        yield found


@pytest.fixture(scope="module")
def points(finder):
    return finder.find(drawn_face())


def asked(picture, points, angles=AHEAD):
    """What it says after enough pictures to know that the face is still."""
    photographer = Photographer()
    for n in range(10):
        answer = photographer(picture, points, angles, n / 30)
    return answer.words


def test_a_good_picture_starts_the_countdown(points):
    assert asked(drawn_face(), points) == "Good! Hold still ... 3"


def test_it_asks_for_what_is_missing(finder, points):
    assert asked(drawn_face(), None) == "I can't see a face"
    for picture, words in [
        (drawn_face(size=0.49), "closer"),
        (drawn_face(right=330), "middle"),
        ((drawn_face() * 0.3).astype(np.uint8), "More light"),
        (np.clip(drawn_face() * 1.8, 0, 255).astype(np.uint8), "Too bright"),
    ]:
        assert words in asked(picture, *finder.find_with_angles(picture)), words
    half = drawn_face()
    half[:, :640] //= 2
    assert "One side is dark" in asked(half, points)
    for angles, words in [((20, 0, 0), "into the camera"), ((0, 25, 0), "chin"), ((0, 0, 12), "up")]:
        assert words in asked(drawn_face(), points, angles)


def test_a_high_camera_that_is_far_away_is_fine(finder):
    # Like the first person who tried it: a face of 176 pixels in a picture of 1280.
    picture = drawn_face(size=0.64)
    assert asked(picture, *finder.find_with_angles(picture)).startswith("Good")


def test_bad_light_is_never_hidden_by_another_problem(finder):
    small = drawn_face(size=0.49)
    bright = np.clip(small * 1.8, 0, 255).astype(np.uint8)
    assert "Too bright" in asked(bright, *finder.find_with_angles(small))


def test_it_notices_closed_eyes_and_an_open_mouth(points):
    closed, talking = points.copy(), points.copy()
    closed[EYES[0][0]] = closed[EYES[0][1]]  # One eye is enough.
    talking[LIPS[1], 1] += 40
    assert asked(drawn_face(), closed) == "Open your eyes"
    assert "Close your mouth" in asked(drawn_face(), talking)


def test_every_check_has_a_short_name_and_a_plain_request(points):
    assert len({name for name, _, _ in CHECKS}) == len(CHECKS)
    look = look_at(drawn_face(), points, AHEAD)
    assert all(test(look) for _, test, _ in CHECKS)
    assert not all(test(replace(look, light=20)) for _, test, _ in CHECKS)


def shoot(points_at, until=6.0):
    """Run it at 30 pictures a second. Return the time of the photo, and the photo."""
    photographer = Photographer()
    for n in range(int(until * 30)):
        picture = drawn_face()
        picture[0, 0] = n % 256  # To know later which picture it was.
        photo = photographer(picture, points_at(n / 30), AHEAD, n / 30).photo
        if photo is not None:
            return n / 30, photo
    return None, None


def test_it_takes_the_photo_after_the_countdown(points):
    when, photo = shoot(lambda _: points)
    assert 3.0 <= when <= 3.6
    assert photo.shape == (720, 1280, 3)
    assert 30 * when - 25 <= photo[0, 0, 0] <= 30 * when  # From the last moment.


def test_a_blink_is_fine_but_is_never_in_the_photo(points):
    closed = points.copy()
    for eye in EYES:
        closed[eye[0]] = closed[eye[1]]
    when, photo = shoot(lambda t: closed if 2.9 < t < 3.1 else points)
    assert when < 3.9
    assert not 2.9 < photo[0, 0, 0] / 30 < 3.1


def test_looking_away_starts_again(points):
    when, _ = shoot(lambda t: None if 1.5 < t < 1.6 else points)
    assert when > 4.5


def test_it_waits_while_the_head_moves(points):
    assert shoot(lambda t: points + (90 * np.sin(4 * t), 0, 0), until=4)[0] is None


def test_the_space_bar_takes_it_anyway_and_q_stops(finder):
    dark = np.zeros((720, 1280, 3), np.uint8)
    assert take_photo.coach(lambda: (True, dark), lambda _: " ", finder) is dark
    assert take_photo.coach(lambda: (True, dark), lambda _: "q", finder) is None


def test_the_whole_way_in_the_window(finder):
    time, shown = iter(n / 30 for n in range(1000)), []

    def show(picture):
        shown.append(picture)
        return ""

    photo = take_photo.coach(lambda: (True, drawn_face()), show, finder, lambda: next(time))
    assert (photo == drawn_face()).all()  # Nothing is written on it, and it isn't mirrored.
    keys = iter(["", "x", "\r"])
    assert take_photo.ask_to_keep(photo, lambda _: next(keys)) == "keep"


def test_an_older_photo_is_never_lost(tmp_path):
    for light in (10, 20, 30):
        file = take_photo.save(np.full((4, 4, 3), light, np.uint8), tmp_path)
    assert file.name == "before.png"
    assert sorted(f.name for f in tmp_path.iterdir()) == [
        "before.png", "before_old_1.png", "before_old_2.png",
    ]  # fmt: skip
