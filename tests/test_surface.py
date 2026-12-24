"""Hidden parts of the face must be known as hidden. Turned heads are made by calculation."""

import numpy as np
import pytest
from drawn_face import drawn_face

from presque import FaceFinder, draw_mask
from presque.surface import TRIANGLES, facing

# "Right" and "left" as the person in the picture would say it.
RIGHT_EDGE, LEFT_EDGE = [234, 127, 93, 132, 58, 172], [454, 356, 323, 361, 288, 397]
RIGHT_EYE, LEFT_EYE, NOSE, FOREHEAD, LIPS = [33, 133], [263, 362], [1], [10], [13]


@pytest.fixture(scope="module")
def ahead():
    with FaceFinder() as finder:
        return finder.find(drawn_face(), 0)


def turned(points, degrees):
    """The face after turning the head. The person's right edge goes away from us."""
    angle, middle = np.radians(degrees), points.mean(axis=0)
    turn = [[np.cos(angle), 0, np.sin(angle)], [0, 1, 0], [-np.sin(angle), 0, np.cos(angle)]]
    return (points - middle) @ np.array(turn).T + middle


def test_the_skin_has_no_holes():
    assert len(TRIANGLES) == 852 and len(np.unique(TRIANGLES)) == 468


def test_looking_ahead_everything_is_seen(ahead):
    seen = facing(ahead)
    assert seen[NOSE + FOREHEAD + RIGHT_EYE + LEFT_EYE].min() > 0.7
    assert seen[LIPS].min() > 0.4  # The edge of a lip curves inward.
    assert seen[RIGHT_EDGE + LEFT_EDGE].min() > 0


@pytest.mark.parametrize("degrees", [25, 40, 55])
def test_turned_the_far_edge_is_hidden_and_the_near_one_is_not(ahead, degrees):
    seen = facing(turned(ahead, degrees))
    assert seen[RIGHT_EDGE].max() < -0.1 and seen[LEFT_EDGE].min() > 0.3
    assert seen[LEFT_EYE + NOSE + LIPS].min() > 0.1
    other = facing(turned(ahead, -degrees))
    assert other[LEFT_EDGE].max() < -0.1 and other[RIGHT_EDGE].min() > 0.3


def test_the_outline_no_longer_crosses_the_far_eye(ahead):
    points = turned(ahead, 40)
    empty = np.zeros((720, 1280, 3), np.uint8)
    outline = (draw_mask(empty, points) == (255, 200, 80)).all(axis=2)
    x, y = points[RIGHT_EYE].mean(axis=0)[:2].round().astype(int)
    assert outline.sum() > 200
    assert not outline[y - 25 : y + 25, x - 40 : x + 40].any()
