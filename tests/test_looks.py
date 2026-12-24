"""The character's ingredients, on the face that is drawn by code."""

import time

import cv2
import numpy as np
import pytest
from drawn_face import drawn_face

from presque import LOOKS, Character, FaceFinder, change
from presque.looks import BOTH_WAYS

CHANGING = [name for name in LOOKS if name != "you"]


def older(picture, points):
    return change(picture, points, LOOKS["older"])


def younger(picture, points):
    return change(picture, points, LOOKS["younger"])


@pytest.fixture(scope="module")
def finder():
    with FaceFinder() as found:
        yield found


def bearded() -> np.ndarray:
    """The drawn face with a dark brown beard of single hairs."""
    picture = drawn_face()
    random = np.random.default_rng(0)
    for x, y in random.uniform((-95, 62), (95, 168), (2600, 2)):
        inside = (x / 118) ** 2 + (y / 176) ** 2 < 1 and not (abs(x) < 52 and 74 < y < 116)
        if inside:
            shade = random.uniform(0.6, 1.5)
            color = tuple(float(c * shade) for c in (38, 50, 70))
            start = (round(640 + x), round(360 + y))
            cv2.line(picture, start, (start[0] + 1, start[1] + 7), color, 2, cv2.LINE_AA)
    return picture


def chin(picture):
    """Lightness and colorfulness of the beard on the chin."""
    lab = cv2.cvtColor(picture[495:520, 610:670], cv2.COLOR_BGR2LAB).astype(float)
    return lab[..., 0].mean(), np.hypot(lab[..., 1] - 128, lab[..., 2] - 128).mean()


def test_an_older_beard_is_lighter_and_gray_and_a_younger_one_is_darker(finder):
    picture = bearded()
    points = finder.find(picture)
    light, color = chin(picture)
    old_light, old_color = chin(older(picture, points))
    assert old_light > light + 40 and old_color < 0.5 * color
    assert chin(younger(picture, points))[0] < light - 5


def roughness(picture) -> float:
    """How much the forehead goes up and down: lines, but not light and shadow."""
    part = cv2.cvtColor(picture[225:285, 622:658], cv2.COLOR_BGR2GRAY).astype(float)
    return float((part - cv2.GaussianBlur(part, (0, 0), 8)).std())


def test_older_has_lines_and_younger_loses_them(finder):
    points = finder.find(drawn_face())
    lined = drawn_face()
    for y in (245, 262):
        cv2.line(lined, (590, y), (690, y), (118, 146, 188), 2, cv2.LINE_AA)
    assert roughness(older(drawn_face(), points)) > roughness(drawn_face()) + 1
    assert roughness(younger(lined, points)) < 0.8 * roughness(lined)


@pytest.mark.parametrize("name", CHANGING)
def test_only_the_face_changes_and_the_original_stays(finder, name):
    picture = drawn_face()
    before, points = picture.copy(), finder.find(picture)
    changed = change(picture, points, LOOKS[name])
    assert (picture == before).all()
    assert changed.shape == picture.shape and changed.dtype == np.uint8
    down, right = np.nonzero(np.abs(changed.astype(int) - picture).max(axis=2) > 6)
    assert len(down) > 2000
    assert right.min() > 470 and right.max() < 810 and down.min() > 130 and down.max() < 580
    for eye in ((582, 325), (698, 325)):  # The eyes stay yours.
        part = np.s_[eye[1] - 5 : eye[1] + 5, eye[0] - 9 : eye[0] + 9]
        assert np.abs(changed[part].astype(int) - picture[part]).mean() < 6


NUMBERS = [n for n, v in Character().as_dict().items() if isinstance(v, float)]


@pytest.mark.parametrize("name", NUMBERS)
def test_every_slider_does_something_and_more_does_more(finder, name):
    picture = bearded()
    points = finder.find(picture)

    def difference(value):
        changed = change(picture, points, Character(**{name: value}))
        return np.abs(changed.astype(int) - picture).sum()

    for way in (1, -1) if name in BOTH_WAYS else (1,):
        assert 0 < difference(0.4 * way) < difference(1.0 * way), way


def test_all_sliders_in_the_middle_is_exactly_you(finder):
    picture = bearded()
    assert (change(picture, finder.find(picture), Character()) == picture).all()


def test_the_lipstick_has_the_color_that_was_chosen(finder):
    picture = drawn_face()
    character = Character(lipstick=1.0, lip_color="#2040c0")
    blue, _, red = change(picture, finder.find(picture), character)[463, 640]
    assert int(blue) > int(red) + 30


def test_a_character_survives_the_way_to_a_file_and_back():
    assert all(Character.read(look.as_dict()) == look for look in LOOKS.values())
    assert Character.read({"beard": 9, "blush": -3}) == Character(beard=1.0, blush=0.0)


@pytest.mark.parametrize(
    "wrong",
    [{"beard": "gray"}, {"beard": True}, {"beard": float("nan")}, {"nose": 1}, [], None,
     {"lip_color": "red"}, {"lip_color": "#12345g"}, {"lip_color": 5}],
)  # fmt: skip
def test_a_wrong_character_is_refused(wrong):
    with pytest.raises(ValueError):
        Character.read(wrong)


@pytest.mark.parametrize("name", CHANGING)
def test_a_face_at_the_edge_of_the_picture_does_no_harm(finder, name):
    picture = drawn_face()
    points = finder.find(picture)
    for away in ((560, 0), (-560, 0), (0, 300), (0, -330), (5000, 5000)):
        moved = points + np.array([*away, 0], np.float32)
        assert change(picture, moved, LOOKS[name]).shape == picture.shape


def test_the_looks_dont_flicker_on_a_still_face(finder):
    """The camera's own noise is always a little different. The makeup must not be."""
    random, points = np.random.default_rng(0), finder.find(bearded())
    for name in CHANGING:
        raw, done = [], []
        for _ in range(8):
            noise = random.normal(0, 3, (720, 1280, 3))
            picture = np.clip(bearded() + noise, 0, 255).astype(np.uint8)
            raw.append(picture[200:540, 510:770].astype(float))
            done.append(change(picture, points, LOOKS[name])[200:540, 510:770].astype(float))
        assert np.std(done, axis=0).mean() < 1.6 * np.std(raw, axis=0).mean()


def test_it_is_fast_enough_for_live_video(finder):
    picture = bearded()
    points = finder.find(picture)
    for name in CHANGING:
        times = []
        for _ in range(15):
            start = time.perf_counter()
            change(picture, points, LOOKS[name])
            times.append(1000 * (time.perf_counter() - start))
        print(f"{name}: {np.median(times):.0f} ms")
        assert np.median(times) < 33
