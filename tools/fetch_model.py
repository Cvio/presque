"""Download the file that finds faces. You need it once. It is about 4 MB.

    uv run python tools/fetch_model.py
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

ADDRESS = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/1/face_landmarker.task"
)
FILE = Path(__file__).resolve().parents[1] / "models" / "face_landmarker.task"
# A fingerprint of the right file. A broken or changed download has another one.
FINGERPRINT = "64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff"


def is_right(data: bytes) -> bool:
    return hashlib.sha256(data).hexdigest() == FINGERPRINT


def main() -> None:
    if FILE.is_file() and is_right(FILE.read_bytes()):
        print(f"It is there already: {FILE}")
        return
    print("Downloading about 4 MB ...")
    with urllib.request.urlopen(ADDRESS, timeout=60) as answer:
        data = answer.read()
    if not is_right(data):
        sys.exit("The download is broken, or the file has changed. Nothing was saved.")
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_bytes(data)
    print(f"Done: {FILE}")


if __name__ == "__main__":
    main()
