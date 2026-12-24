"""The character screen: change your own face with sliders, live, in your browser.

    uv run python tools/character_screen.py

Only this PC can open the page. Pictures are saved only when you press the button for it.
"""

import argparse
import json
import os
import re
import sys
import threading
import time
import webbrowser
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import cv2
import numpy as np

from find_camera import find_camera, quiet
from presque import LOOKS, Character, FaceFinder, LiveParts, PartFinder, Steady, change

ROOT = Path(__file__).resolve().parents[1]
PAGE = Path(__file__).with_name("character_screen.html")
LONGEST = 10_000  # Bytes that the page may send at once.


class Zoom:
    """Cuts out the part with the face, and follows it slowly, like a calm cameraman."""

    ROOM = 3.4  # How many faces fit next to each other.
    SPEED = 0.12

    def __init__(self) -> None:
        self._place: np.ndarray | None = None  # The middle, and the width.

    def __call__(self, picture: np.ndarray, points: np.ndarray | None) -> np.ndarray:
        height, width = picture.shape[:2]
        if points is not None:
            low, high = points[:, :2].min(axis=0), points[:, :2].max(axis=0)
            wanted = np.array([*(low + high) / 2, self.ROOM * (high[0] - low[0])])
            if self._place is None:
                self._place = wanted
            self._place = self._place + self.SPEED * (wanted - self._place)
        if self._place is None:
            return picture
        x, y, size = self._place
        wide = int(np.clip(size, 160, min(width, height * 16 / 9)))
        tall = int(wide * 9 / 16)
        left = int(np.clip(x - wide / 2, 0, width - wide))
        top = int(np.clip(y - tall / 2, 0, height - tall))
        return picture[top : top + tall, left : left + wide]


class Studio:
    """Takes pictures, changes the face, and keeps the newest one for the page."""

    def __init__(
        self, read: Callable, finder: FaceFinder, parts: Callable, folder: Path = ROOT
    ) -> None:
        self._read, self._finder, self._parts = read, finder, parts
        self.characters, self.photos = folder / "characters", folder / "photos"
        self.character, self.real, self.zoom = LOOKS["you"], False, True
        self.face, self.ms, self.error = False, 0.0, ""
        self._news = threading.Condition()
        self._jpeg, self._number, self._changed = b"", 0, None
        self._going = True

    def work(self) -> None:
        """Run until `stop`. It never raises: a problem goes to `error`, for the page."""
        steady, zoom, failures = Steady(), Zoom(), 0
        while self._going:
            try:
                ok, picture = self._read()
                failures = 0 if ok else failures + 1
                if not ok:
                    if failures == 100:
                        self.error = (
                            "The camera stopped. Maybe another app took it, or it was unplugged. "
                            "Check that, then start Presque again."
                        )
                    time.sleep(0.02)
                    continue
                start = time.perf_counter()
                points = steady(self._finder.find(picture), round(1000 * start))
                parts = self._parts(picture, points)
                if points is not None and not self.real:
                    picture = change(picture, points, self.character, parts)
                if self.zoom:
                    picture = zoom(picture, points)
                self.face, self.error = points is not None, ""
                mirrored = cv2.flip(picture, 1)
                jpeg = cv2.imencode(".jpg", mirrored, [cv2.IMWRITE_JPEG_QUALITY, 88])[1]
                self.ms += 0.1 * (1000 * (time.perf_counter() - start) - self.ms)
                with self._news:
                    self._jpeg, self._changed = jpeg.tobytes(), picture
                    self._number += 1
                    self._news.notify_all()
            except Exception as error:  # noqa: BLE001
                self.error = f"Something went wrong with a picture: {error}"
                time.sleep(0.2)

    def stop(self) -> None:
        self._going = False
        with self._news:
            self._news.notify_all()

    def pictures(self):
        """Every new picture as a JPEG, until it stops."""
        last = 0
        while self._going:
            with self._news:
                self._news.wait_for(lambda: self._number != last or not self._going, timeout=1)
                if self._number == last:
                    continue
                last, jpeg = self._number, self._jpeg
            yield jpeg

    def saved(self) -> dict[str, dict]:
        """The characters that you saved, by name. A broken file is left out."""
        found = {}
        for file in sorted(self.characters.glob("*.json")):
            try:
                found[file.stem] = Character.read(json.loads(file.read_text("utf-8"))).as_dict()
            except (OSError, ValueError):
                continue
        return found

    def _file(self, name: object) -> Path:
        name = name.strip() if isinstance(name, str) else ""
        if not re.fullmatch(r"[\w][\w \-]{0,39}", name):
            raise ValueError("Use a name with letters, numbers, and spaces, up to 40 of them.")
        if name.lower() in LOOKS:
            raise ValueError(f'"{name}" is one of the ready-made ones. Take another name.')
        return self.characters / f"{name}.json"

    def save(self, name: object) -> None:
        file = self._file(name)
        self.characters.mkdir(exist_ok=True)
        file.write_text(json.dumps(self.character.as_dict(), indent=1), encoding="utf-8")

    def delete(self, name: object) -> None:
        self._file(name).unlink(missing_ok=True)

    def take_picture(self) -> str:
        """Save what is on the screen now. Return the file's name."""
        if self._changed is None:
            raise ValueError("There is no picture yet. Wait a moment.")
        self.photos.mkdir(exist_ok=True)
        file = self.photos / f"character_{time.strftime('%Y-%m-%d_%H-%M-%S')}.png"
        file.write_bytes(cv2.imencode(".png", self._changed)[1].tobytes())
        return file.name


def make_server(studio: Studio, port: int) -> ThreadingHTTPServer:
    """The page and its buttons. 127.0.0.1 means that only this PC can open it."""

    class Answer(BaseHTTPRequestHandler):
        def log_message(self, *_: object) -> None:
            pass  # No line for every request.

        def _send(self, body: bytes, kind: str, code: int = 200) -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, code: int = 200, **values: object) -> None:
            self._send(json.dumps(values).encode(), "application/json", code)

        def _from_here(self) -> bool:
            """Another website must not be able to look, or to press the buttons."""
            here = {f"{name}:{self.server.server_port}" for name in ("localhost", "127.0.0.1")}
            origin = self.headers.get("Origin")
            own = self.headers.get("Sec-Fetch-Site", "none") in ("none", "same-origin")
            if self.headers.get("Host") in here and own and (
                origin is None or origin.removeprefix("http://") in here
            ):
                return True
            self._json(403, error="Only the page of Presque may do this.")
            return False

        def do_GET(self) -> None:
            if not self._from_here():
                return
            if self.path == "/":
                self._send(PAGE.read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/start":
                looks = {name: look.as_dict() for name, look in LOOKS.items()}
                now = studio.character.as_dict()
                self._json(
                    looks=looks, saved=studio.saved(), now=now, real=studio.real, zoom=studio.zoom
                )
            elif self.path == "/status":
                self._json(face=studio.face, ms=round(studio.ms), error=studio.error)
            elif self.path == "/video":
                self._video()
            else:
                self._json(404, error="There is nothing here.")

        def _video(self) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=picture")
            self.end_headers()
            try:
                for jpeg in studio.pictures():
                    head = f"--picture\r\nContent-Type: image/jpeg\r\nContent-Length: {len(jpeg)}"
                    self.wfile.write(head.encode() + b"\r\n\r\n" + jpeg + b"\r\n")
            except OSError:
                pass  # The page was closed.

        def do_POST(self) -> None:
            try:
                length = max(int(self.headers.get("Content-Length") or 0), 0)
                # Listen to the end before saying no. Otherwise Windows may report a broken
                # connection, and the answer is lost.
                body = self.rfile.read(min(length, 100 * LONGEST))
                if not self._from_here():
                    return
                if length > LONGEST:
                    raise ValueError("That is too much at once.")
                sent = json.loads(body or b"{}")
                if not isinstance(sent, dict):
                    raise ValueError("That isn't a request that I know.")
                self._do(sent)
            except (ValueError, OSError) as error:
                self._json(400, error=str(error))

        def _do(self, sent: dict) -> None:
            if self.path == "/character":
                studio.character = Character.read(sent)
                self._json(ok=True)
            elif self.path == "/real":
                studio.real = bool(sent.get("on"))
                self._json(ok=True)
            elif self.path == "/zoom":
                studio.zoom = bool(sent.get("on"))
                self._json(ok=True)
            elif self.path == "/save":
                studio.save(sent.get("name"))
                self._json(saved=studio.saved())
            elif self.path == "/delete":
                studio.delete(sent.get("name"))
                self._json(saved=studio.saved())
            elif self.path == "/picture":
                self._json(name=studio.take_picture())
            elif self.path == "/stop":
                self._json(ok=True)
                threading.Thread(target=self.server.shutdown).start()
            else:
                self._json(404, error="There is nothing here.")

    server = ThreadingHTTPServer(("127.0.0.1", port), Answer)
    server.daemon_threads = True
    return server


def from_photo(photo: Path) -> Callable[[], tuple[bool, np.ndarray]]:
    """Read a photo again and again, as if it were a camera."""
    picture = cv2.imdecode(np.frombuffer(photo.read_bytes(), np.uint8), cv2.IMREAD_COLOR)
    if picture is None:
        raise OSError(f"{photo} isn't a picture that I can open.")

    def read() -> tuple[bool, np.ndarray]:
        time.sleep(1 / 15)
        return True, picture

    return read


def main() -> None:
    parser = argparse.ArgumentParser(description="Change your own face with sliders, live.")
    parser.add_argument(
        "--camera", type=int, help="its number, such as 0 (default: the first one that works)"
    )
    parser.add_argument(
        "--photo", action="store_true", help="use your photo from take_photo.py, not the camera"
    )
    parser.add_argument("--port", type=int, default=8082)
    options = parser.parse_args()
    print("Starting. This takes a few seconds ...")
    camera = None
    try:
        with quiet():
            finder = FaceFinder(ROOT / "models" / "face_landmarker.task")
            parts = LiveParts(PartFinder(ROOT / "models" / "selfie_multiclass.tflite"))
            if options.photo:
                before = ROOT / "photos" / "before.png"
                if not before.is_file():
                    raise OSError("There is no photo yet. Take one with tools/take_photo.py.")
                read = from_photo(before)
            else:
                camera, _ = find_camera(options.camera)
                read = camera.read
    except OSError as error:
        sys.exit(f"\n{error}")
    studio = Studio(read, finder, parts)
    try:
        server = make_server(studio, options.port)
    except OSError:
        sys.exit(f"\nPort {options.port} is taken. Is Presque running already? Close that one.")
    worker = threading.Thread(target=studio.work, daemon=True)
    address = f"http://localhost:{options.port}"
    print(f"\nREADY. Your browser opens now. If it doesn't, open {address}")
    print("To stop, press the Stop button on the page, or Ctrl+C here.", flush=True)
    threading.Timer(0.5, webbrowser.open, [address]).start()
    try:
        worker.start()
        with quiet(), parts:
            server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        pass
    finally:
        studio.stop()
        worker.join(timeout=2)
        if camera is not None:
            camera.release()
    print("Stopped.", flush=True)
    os._exit(0)  # An open page must not keep the program alive.


if __name__ == "__main__":
    main()
