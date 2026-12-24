"""Calm when the face is still, and not late when it moves."""

import numpy as np

from presque import Steady

STEP = 33  # Milliseconds from one picture to the next.


def face() -> np.ndarray:
    points = np.random.default_rng(1).uniform(500, 780, (478, 2)).astype(np.float32)
    points[234], points[454] = (500, 360), (780, 360)
    return points


def shiver(series) -> float:
    return float(np.std(np.array(series), axis=0).mean())


def test_a_still_face_gets_much_calmer():
    random, steady = np.random.default_rng(0), Steady()
    raw = [face() + random.normal(0, 0.8, (478, 2)) for _ in range(120)]
    calm = [steady(points, STEP * n) for n, points in enumerate(raw)]
    print(f"shiver: {shiver(raw[30:]):.2f} pixels before, {shiver(calm[30:]):.2f} after")
    assert shiver(calm[30:]) < 0.4 * shiver(raw[30:])


def furthest_behind(pixels_a_second: float) -> float:
    steady, late = Steady(), []
    for n in range(60):
        real = face() + (pixels_a_second * STEP * n / 1000, 0)
        late.append(np.abs(steady(real, STEP * n) - real).max())
    return max(late[10:])


def test_a_moving_face_is_not_late():
    slow, fast = furthest_behind(60), furthest_behind(600)
    print(f"behind: {slow:.1f} pixels when slow, {fast:.1f} when fast")
    assert slow < 4 and fast < 8


def test_only_the_part_that_moves_wakes_up():
    random, steady, seen = np.random.default_rng(0), Steady(), []
    for n in range(90):
        points = face() + random.normal(0, 0.8, (478, 2))
        points[:40, 1] += 15 * np.sin(n / 3)  # Like lips that talk.
        seen.append(steady(points, STEP * n))
    assert shiver(np.array(seen)[30:, 40:]) < 0.4


def test_a_new_face_starts_fresh():
    steady = Steady()
    steady(face(), 0)
    assert steady(None, STEP) is None
    assert (steady(face() + 300, 2 * STEP) == face() + 300).all()


def test_the_same_time_twice_does_no_harm():
    steady = Steady()
    first = steady(face(), 5)
    assert (steady(face() + 1, 5) == first).all()
