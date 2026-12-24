"""Draw a simple mask on a face. It shows if the points stay on the face."""

import cv2
import numpy as np
from mediapipe.tasks.python import vision

from presque.surface import facing

LINES = vision.FaceLandmarksConnections
PARTS = {
    "outline": (LINES.FACE_LANDMARKS_FACE_OVAL, (255, 200, 80)),
    "left eye": (LINES.FACE_LANDMARKS_LEFT_EYE, (80, 255, 80)),
    "right eye": (LINES.FACE_LANDMARKS_RIGHT_EYE, (80, 255, 80)),
    "left eyebrow": (LINES.FACE_LANDMARKS_LEFT_EYEBROW, (80, 220, 255)),
    "right eyebrow": (LINES.FACE_LANDMARKS_RIGHT_EYEBROW, (80, 220, 255)),
    "lips": (LINES.FACE_LANDMARKS_LIPS, (120, 120, 255)),
}


HIDDEN = -0.08  # A little below 0, so that the edge doesn't flicker when you look ahead.


def draw_mask(picture: np.ndarray, points: np.ndarray) -> np.ndarray:
    """Return a copy of the picture with lines on the face, where the camera sees it.

    The original stays as it is.
    """
    drawn = picture.copy()
    places = np.rint(points[:, :2]).astype(int)
    seen = facing(points) > HIDDEN
    for lines, color in PARTS.values():
        for line in lines:
            if not (seen[line.start] and seen[line.end]):
                continue
            start, end = tuple(map(int, places[line.start])), tuple(map(int, places[line.end]))
            cv2.line(drawn, start, end, color, 2, cv2.LINE_AA)
    return drawn
