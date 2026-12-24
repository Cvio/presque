"""Which parts of the face can the camera see?

The finder also guesses the parts that are hidden, as if the head were made of glass. When
you turn your head, the far cheek is behind your nose, but its points are still there. So
we ask for each point: does the skin there face the camera, or face away from it?
"""

import numpy as np
from mediapipe.tasks.python import vision

NOSE = 1
_LINES = vision.FaceLandmarksConnections.FACE_LANDMARKS_TESSELATION


def _triangles() -> np.ndarray:
    """The skin as small triangles between the points, all going round the same way."""
    # The list has three lines for each triangle, one after the other.
    corners = [
        list(dict.fromkeys(p for line in _LINES[i : i + 3] for p in (line.start, line.end)))
        for i in range(0, len(_LINES), 3)
    ]
    # Two neighbors go round the same way if they pass their shared line in opposite ways.
    beside: dict[frozenset, list[int]] = {}
    for number, (a, b, c) in enumerate(corners):
        for line in ((a, b), (b, c), (c, a)):
            beside.setdefault(frozenset(line), []).append(number)
    done, waiting = {0}, [0]
    while waiting:
        a, b, c = corners[waiting.pop()]
        for start, end in ((a, b), (b, c), (c, a)):
            for other in beside[frozenset((start, end))]:
                if other in done:
                    continue
                x, y, z = corners[other]
                if (start, end) in ((x, y), (y, z), (z, x)):
                    corners[other] = [x, z, y]
                done.add(other)
                waiting.append(other)
    return np.array(corners)


TRIANGLES = _triangles()


def facing(points: np.ndarray) -> np.ndarray:
    """How much the skin at each point faces the camera.

    1 is straight at the camera, 0 is seen from the side, and less than 0 is hidden.
    points: from FaceFinder, with their depth.
    """
    a, b, c = (points[TRIANGLES[:, corner]] for corner in range(3))
    outward = np.cross(b - a, c - a)
    # Add up the directions of all triangles around each point.
    corners = TRIANGLES.T.ravel()
    at_points = np.stack(
        [np.bincount(corners, np.tile(outward[:, axis], 3), len(points)) for axis in range(3)],
        axis=1,
    )
    length = np.linalg.norm(at_points, axis=1)
    toward = -at_points[:, 2] / np.maximum(length, 1e-9)
    # The finder only works when it sees the nose. So the nose tells which side is out.
    return toward if toward[NOSE] > 0 else -toward
