"""Stop the points from shivering, without making them late.

The finder's guess is a tiny bit different in every picture, also when nobody moves. So we
look at how far each point jumped. A tiny jump is probably only shivering, so we take a
small part of it. A bigger jump is a real movement, so we take all of it, at once.

That is why a point can never be more than about 4 pixels late: as soon as it falls behind
further than that, the jump is big, and it catches up in the same picture.
"""

import math
from collections import deque

import numpy as np

LEFT, RIGHT = 234, 454  # The two sides of the face, to know how wide it is.


class Steady:
    """Calms the points of one face. Give it every picture's points, in order.

    calm: how much a still point is mixed with the last ones. Lower is calmer.
    shiver, movement: a jump smaller than the first is shivering, and one larger than the
        second is a movement. In face widths, so that near and far faces work the same.
        For a face of 280 pixels, these are about 3 and 8 pixels.
    """

    def __init__(self, calm: float = 0.6, shiver: float = 0.012, movement: float = 0.03) -> None:
        self.calm, self.shiver, self.movement = calm, shiver, movement
        self.reset()

    def reset(self) -> None:
        """Forget the last points."""
        self._points = self._time_ms = None

    def __call__(self, points: np.ndarray | None, time_ms: int) -> np.ndarray | None:
        """Return the calmed points. None means that there was no face in this picture."""
        if points is None:
            self.reset()
            return None
        if self._points is None:
            self._points, self._time_ms = points, time_ms
        if time_ms <= self._time_ms:
            return self._points
        seconds = (time_ms - self._time_ms) / 1000
        jump = points - self._points
        # Without the depth, because that is only a guess, and it shivers more.
        width = max(float(np.linalg.norm((points[RIGHT] - points[LEFT])[:2])), 1.0)
        far = np.linalg.norm(jump[:, :2], axis=1, keepdims=True) / width
        moving = np.clip((far - self.shiver) / (self.movement - self.shiver), 0, 1)
        moving = moving * moving * (3 - 2 * moving)  # Softly from one to the other.
        still = 1 / (1 + 1 / (2 * math.pi * self.calm * seconds))
        share = still + (1 - still) * moving
        self._points = (self._points + share * jump).astype(np.float32)
        self._time_ms = time_ms
        return self._points


class ShiverMeter:
    """Says how much a still face shivers, in pixels, over the last second or so."""

    def __init__(self, pictures: int = 30) -> None:
        self._last: deque[np.ndarray] = deque(maxlen=pictures)

    def __call__(self, points: np.ndarray | None) -> float | None:
        """Return the shiver, or None while there aren't enough pictures yet."""
        if points is None:
            self._last.clear()
            return None
        self._last.append(points[:, :2])
        if len(self._last) < self._last.maxlen:
            return None
        # From one picture to the next. A slow movement of the head hardly counts then.
        steps = np.diff(np.array(self._last), axis=0)
        return float(np.linalg.norm(steps, axis=2).mean())
