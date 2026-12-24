"""A face drawn by code, so that no photo of a real person is ever needed for a test."""

import cv2
import numpy as np


def drawn_face(right: int = 0, down: int = 0, size: float = 1.0) -> np.ndarray:
    """Return a 720 x 1280 picture. The face moves by `right` and `down` pixels."""
    picture = np.full((720, 1280, 3), (200, 190, 180), np.uint8)

    def at(x: float, y: float) -> tuple[int, int]:
        return round(640 + right + x * size), round(360 + down + y * size)

    def oval(x, y, wide, high, color, start=0, end=360, line=-1):
        axes = (round(wide * size), round(high * size))
        cv2.ellipse(picture, at(x, y), axes, 0, start, end, color, line, cv2.LINE_AA)

    skin, dark, lips = (150, 180, 225), (40, 50, 70), (95, 95, 190)
    oval(0, -40, 158, 200, dark)  # Hair.
    oval(0, 300, 75, 150, (135, 165, 210))  # Neck.
    oval(0, 0, 140, 185, skin)
    for side in (-1, 1):
        oval(side * 58, -35, 27, 13, (250, 250, 250))
        oval(side * 58, -35, 11, 11, (60, 70, 90))
        oval(side * 58, -35, 5, 5, (10, 10, 10))
        oval(side * 58, -35, 27, 13, dark, 180, 360, 3)
        oval(side * 58, -62, 36, 13, dark, 200, 340, 7)
        oval(side * 13, 42, 7, 4, (90, 115, 165))  # Nostrils.
    oval(0, 33, 24, 15, (120, 150, 200), 20, 160, 3)
    oval(0, 95, 46, 14, lips)
    oval(0, 94, 44, 3, (60, 60, 120))
    return cv2.GaussianBlur(picture, (0, 0), 2)
