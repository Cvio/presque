"""Download the two files that Presque needs. You need them once. It is about 20 MB.

    uv run python tools/fetch_model.py
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "models"
MAKER = "https://storage.googleapis.com/mediapipe-models/"
# For each file: what it is for, its address, and its fingerprint. A broken or changed
# download has another fingerprint.
FILES = {
    "face_landmarker.task": (
        "finds the parts of a face",
        MAKER + "face_landmarker/face_landmarker/float16/1/face_landmarker.task",
        "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff",
    ),
    "selfie_multiclass.tflite": (
        "tells a beard from a sweater",
        MAKER + "image_segmenter/selfie_multiclass_256x256/float32/1/"
        "selfie_multiclass_256x256.tflite",
        "c6748b1253a99067ef71f7e26ca71096cd449baefa8f101900ea23016507e0e0",
    ),
}


def is_right(data: bytes, fingerprint: str) -> bool:
    return hashlib.sha256(data).hexdigest() == fingerprint


def main() -> None:
    for name, (purpose, address, fingerprint) in FILES.items():
        file = FOLDER / name
        if file.is_file() and is_right(file.read_bytes(), fingerprint):
            print(f"Already there: {name}, which {purpose}")
            continue
        print(f"Downloading {name}, which {purpose} ...")
        try:
            with urllib.request.urlopen(address, timeout=60) as answer:
                data = answer.read()
        except OSError as error:
            sys.exit(f"The download didn't work. Are you online? Then try again. ({error})")
        if not is_right(data, fingerprint):
            sys.exit(f"{name} came broken, or it has changed. It wasn't saved. Try again.")
        FOLDER.mkdir(exist_ok=True)
        file.write_bytes(data)
        print(f"Done: {file}")


if __name__ == "__main__":
    main()
