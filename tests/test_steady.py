"""Calm when the face is still, and not late when it moves."""

import numpy as np
import pytest

from presque import ShiverMeter, Steady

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
    assert shiver(calm[30:]) < 0.35 * shiver(raw[30:])


@pytest.mark.parametrize("pixels_a_second", [60, 150, 600, 1200, 3000])
def test_a_face_that_starts_to_move_is_not_late(pixels_a_second):
    """Every picture counts, the first ones too. That is where you see it."""
    steady, late = Steady(), []
    for n in range(40):
        real = face() + (pixels_a_second * STEP * max(n - 10, 0) / 1000, 0)
        late.append(np.abs(steady(real, STEP * n) - real).max())
    print(f"behind: {max(late):.1f} pixels at {pixels_a_second} a second")
    assert max(late) < 4.5


def test_only_the_part_that_moves_wakes_up():
    random, steady, seen = np.random.default_rng(0), Steady(), []
    for n in range(90):
        points = face() + random.normal(0, 0.8, (478, 2))
        points[:40, 1] += 15 * np.sin(n / 3)  # Like lips that talk.
        seen.append(steady(points, STEP * n))
    assert shiver(np.array(seen)[30:, 40:]) < 0.45


def test_a_new_face_starts_fresh():
    steady = Steady()
    steady(face(), 0)
    assert steady(None, STEP) is None
    assert (steady(face() + 300, 2 * STEP) == face() + 300).all()


def test_the_same_time_twice_does_no_harm():
    steady = Steady()
    first = steady(face(), 5)
    assert (steady(face() + 1, 5) == first).all()


def test_the_meter_sees_shivering_but_not_a_slow_movement():
    random, still, slow, shaking = np.random.default_rng(0), *(ShiverMeter() for _ in range(3))
    for n in range(40):
        numbers = (
            still(face()),
            slow(face() + 0.3 * n),
            shaking(face() + random.normal(0, 1, (478, 2))),
        )
    assert numbers[0] == 0 and numbers[1] < 0.5 and 1.5 < numbers[2] < 2.1


def test_the_meter_waits_for_enough_pictures():
    meter = ShiverMeter(3)
    assert meter(face()) is None and meter(face()) is None and meter(face()) == 0
    assert meter(None) is None and meter(face()) is None
