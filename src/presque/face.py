"""Find a face in a picture, and say where its parts are.

A picture is a NumPy array of shape (height, width, 3), with the colors in the order
blue, green, red. That is how OpenCV gives us a camera picture.
"""

from pathlib import Path

import cv2
import mediapipe
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision

MODEL = Path("models") / "face_landmarker.task"


class FaceFinder:
    """Finds one face, picture after picture. Use it with `with`."""

    def __init__(self, model: Path = MODEL) -> None:
        if not model.is_file():
            raise FileNotFoundError(
                f"{model} isn't there. Get it with: uv run python tools/fetch_model.py"
            )
        # The file is read here, because the library has trouble with some paths.
        options = vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_buffer=model.read_bytes()),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
        )
        self._finder = vision.FaceLandmarker.create_from_options(options)
        self._last_ms = -1

    def find(self, picture: np.ndarray, time_ms: int) -> np.ndarray | None:
        """Return the points of the face, or None if there is no face.

        time_ms: when the picture was taken. It must grow with every picture, because
            the finder uses the last picture to find the face faster in the next one.
        The points have the shape (478, 3): how far right, how far down, and how deep, in
        pixels. The depth is a guess. Smaller is closer to the camera.
        Point number 1 is always the tip of the nose, number 13 the upper lip, and so on.
        """
        self._last_ms = max(time_ms, self._last_ms + 1)
        colors = cv2.cvtColor(picture, cv2.COLOR_BGR2RGB)
        image = mediapipe.Image(image_format=mediapipe.ImageFormat.SRGB, data=colors)
        faces = self._finder.detect_for_video(image, self._last_ms).face_landmarks
        if not faces:
            return None
        height, width = picture.shape[:2]
        # The library counts the depth in picture widths, like the first number.
        return np.array([(p.x * width, p.y * height, p.z * width) for p in faces[0]], np.float32)

    def close(self) -> None:
        self._finder.close()

    def __enter__(self) -> "FaceFinder":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
