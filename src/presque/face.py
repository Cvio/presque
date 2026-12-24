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
    """Finds one face in a picture. Use it with `with`."""

    def __init__(self, model: Path = MODEL) -> None:
        if not model.is_file():
            raise FileNotFoundError(
                f"{model} isn't there. Get it with: uv run python tools/fetch_model.py"
            )
        # The file is read here, because the library has trouble with some paths.
        options = vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_buffer=model.read_bytes()),
            # Each picture alone. The video mode smooths the points itself, and that made
            # them late. `Steady` does it better.
            running_mode=vision.RunningMode.IMAGE,
            num_faces=1,
            output_facial_transformation_matrixes=True,
        )
        self._finder = vision.FaceLandmarker.create_from_options(options)

    def find(self, picture: np.ndarray) -> np.ndarray | None:
        """Return the points of the face, or None if there is no face.

        The points have the shape (478, 3): how far right, how far down, and how deep, in
        pixels. The depth is a guess. Smaller is closer to the camera.
        Point number 1 is always the tip of the nose, number 13 the upper lip, and so on.
        """
        return self.find_with_angles(picture)[0]

    def find_with_angles(
        self, picture: np.ndarray
    ) -> tuple[np.ndarray | None, tuple[float, float, float] | None]:
        """Return the points, and how the head is turned: sideways, up or down, tilted.

        The angles are in degrees. All three are 0 when the face looks into the camera.
        """
        colors = cv2.cvtColor(picture, cv2.COLOR_BGR2RGB)
        image = mediapipe.Image(image_format=mediapipe.ImageFormat.SRGB, data=colors)
        found = self._finder.detect(image)
        if not found.face_landmarks:
            return None, None
        height, width = picture.shape[:2]
        # The library counts the depth in picture widths, like the first number.
        points = [(p.x * width, p.y * height, p.z * width) for p in found.face_landmarks[0]]
        turn = np.asarray(found.facial_transformation_matrixes[0])[:3, :3]
        right, ahead = turn[:, 0], turn[:, 2]  # Where the ear and the nose point to.
        sideways = np.degrees(np.arctan2(ahead[0], ahead[2]))
        up = np.degrees(np.arctan2(ahead[1], np.hypot(ahead[0], ahead[2])))
        tilted = np.degrees(np.arctan2(right[1], right[0]))
        return np.array(points, np.float32), (float(sideways), float(up), float(tilted))

    def close(self) -> None:
        self._finder.close()

    def __enter__(self) -> "FaceFinder":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
