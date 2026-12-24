"""Stop the points from shivering, without making them late.

The finder's guess is a tiny bit different in every picture, also when nobody moves. So
we mix each new guess with the last ones. That makes a still face calm, but it would make
a moving face late. So the mix changes: a slow point is mixed a lot, and a fast one hardly
at all. The method is known as the "One Euro filter" (Casiez, Roussel, and Vogel, 2012).
"""

import math

import numpy as np

LEFT, RIGHT = 234, 454  # The two sides of the face, to know how wide it is.


class Steady:
    """Calms the points of one face. Give it every picture's points, in order.

    calm: how much a still point is mixed. Lower is calmer.
    quick: how fast the mixing stops when a point moves. Higher is quicker.
    """

    def __init__(self, calm: float = 1.0, quick: float = 9.0) -> None:
        self.calm, self.quick = calm, quick
        self.reset()

    def reset(self) -> None:
        """Forget the last points."""
        self._points = self._speed = self._time_ms = None

    def __call__(self, points: np.ndarray | None, time_ms: int) -> np.ndarray | None:
        """Return the calmed points. None means that there was no face in this picture."""
        if points is None:
            self.reset()
            return None
        if self._points is None or time_ms <= self._time_ms:
            if self._points is None:
                self._points, self._speed = points, np.zeros((len(points), 1), np.float32)
                self._time_ms = time_ms
            return self._points
        seconds = (time_ms - self._time_ms) / 1000
        # In face widths a second, so that it works the same near and far from the camera.
        width = max(float(np.linalg.norm(points[RIGHT] - points[LEFT])), 1.0)
        speed = (points - self._points) / seconds / width
        self._speed = self._speed + _share(1.0, seconds) * (speed - self._speed)
        how_fast = np.linalg.norm(self._speed, axis=1, keepdims=True)
        share = _share(self.calm + self.quick * how_fast, seconds)
        self._points = (self._points + share * (points - self._points)).astype(np.float32)
        self._time_ms = time_ms
        return self._points


def _share(per_second, seconds: float):
    """How much of the new guess to take, from 0 (nothing) to 1 (all of it)."""
    return 1 / (1 + 1 / (2 * math.pi * per_second * seconds))
