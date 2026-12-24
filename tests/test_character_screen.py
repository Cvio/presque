"""The character screen, without a camera and without a browser."""

import http.client
import json
import sys
import threading
import time
from pathlib import Path

import cv2
import numpy as np
import pytest
from drawn_face import drawn_face

from presque import LOOKS, FaceFinder

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.append(str(TOOLS))
import character_screen  # noqa: E402


class Camera:
    """Gives the drawn face, or whatever the test puts into `now`."""

    def __init__(self):
        self.now = (True, drawn_face())

    def __call__(self):
        time.sleep(0.01)
        if isinstance(self.now, Exception):
            raise self.now
        return self.now


@pytest.fixture
def page(tmp_path):
    camera = Camera()
    with FaceFinder() as finder:
        studio = character_screen.Studio(camera, finder, lambda *_: None, tmp_path)
        server = character_screen.make_server(studio, 0)
        threads = [threading.Thread(target=studio.work), threading.Thread(target=server.serve_forever)]
        for thread in threads:
            thread.start()
        port = server.server_port

        def ask(path, body=None, **headers):
            line = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            headers = {"Host": f"localhost:{port}", **headers}
            sent = body if isinstance(body, bytes) else json.dumps(body).encode()
            line.request("GET" if body is None else "POST", path, None if body is None else sent, headers)
            answer = line.getresponse()
            data = answer.read()
            line.close()
            is_json = answer.headers["Content-Type"] == "application/json"
            return answer.status, json.loads(data) if is_json else data

        studio.zoom = False  # The tests for the zoom turn it on.
        ask.studio, ask.camera, ask.port, ask.threads = studio, camera, port, threads
        yield ask
        studio.stop()
        server.shutdown()
        server.server_close()
        for thread in threads:
            thread.join()


def picture(ask, after=3):
    """What the page shows, a few pictures later."""
    pictures = ask.studio.pictures()
    for _ in range(after):
        jpeg = next(pictures)
    return cv2.imdecode(np.frombuffer(jpeg, np.uint8), cv2.IMREAD_COLOR).astype(int)


def test_the_page_and_its_first_values(page):
    assert b"Presque" in page("/")[1]
    code, start = page("/start")
    assert code == 200 and list(start["looks"]) == list(LOOKS)
    assert start["now"] == LOOKS["you"].as_dict() and start["saved"] == {}


def test_every_slider_on_the_page_is_a_real_ingredient():
    text = (TOOLS / "character_screen.html").read_text(encoding="utf-8")
    assert all(f"{name}:" in text or f'"{name}"' in text for name in LOOKS["you"].as_dict())


def test_a_slider_changes_the_live_picture_and_the_real_me_shows_the_old_one(page):
    before = picture(page)
    assert page("/character", LOOKS["older"].as_dict())[0] == 200
    assert np.abs(picture(page) - before).mean() > 0.5
    page("/real", {"on": True})
    assert np.abs(picture(page) - before).mean() < 0.1
    page("/real", {"on": False})
    assert np.abs(picture(page) - before).mean() > 0.5


def test_the_zoom_makes_the_face_larger_and_can_be_turned_off(page):
    assert picture(page).shape == (720, 1280, 3)
    page("/zoom", {"on": True})
    closer = picture(page)
    assert closer.shape[1] < 1100 and abs(closer.shape[1] / closer.shape[0] - 16 / 9) < 0.02
    page("/zoom", {"on": False})
    assert picture(page).shape == (720, 1280, 3)


def test_the_zoom_moves_calmly_and_never_leaves_the_picture():
    zoom, whole = character_screen.Zoom(), np.zeros((720, 1280, 3), np.uint8)
    whole[:, :, 0] = np.arange(1280) // 6  # To see which part was cut out.
    assert zoom(whole, None).shape == whole.shape
    lefts = []
    for x in [200] * 5 + [1200] * 60:
        face = np.array([[x - 80, 300, 0], [x + 80, 500, 0]], np.float32)
        part = zoom(whole, face)
        assert part.shape == (306, 544, 3)
        lefts.append(6 * int(part[0, 0, 0]))
    assert lefts[0] == 0 and lefts[-1] >= 725
    assert max(np.diff(lefts)) < 140


def test_save_use_and_delete_a_character(page, tmp_path):
    page("/character", {"beard": 0.5})
    assert page("/save", {"name": "Grandpa Joe"})[1]["saved"]["Grandpa Joe"]["beard"] == 0.5
    (tmp_path / "characters" / "broken.json").write_text("{")
    assert list(page("/start")[1]["saved"]) == ["Grandpa Joe"]
    assert page("/delete", {"name": "Grandpa Joe"})[1]["saved"] == {}


@pytest.mark.parametrize("name", ["", "  ", "../evil", "a/b", "C:x", "older", "x" * 41, 5, None])
def test_a_bad_name_is_refused_in_plain_words(page, name, tmp_path):
    code, answer = page("/save", {"name": name})
    assert code == 400 and "name" in answer["error"]
    assert not list(tmp_path.rglob("*.json"))


def test_a_picture_is_only_saved_when_you_ask(page, tmp_path):
    picture(page)
    assert not list(tmp_path.rglob("*.png"))
    name = page("/picture", {})[1]["name"]
    assert [file.name for file in (tmp_path / "photos").iterdir()] == [name]


def test_another_website_may_do_nothing(page):
    for headers in (
        {"Origin": "http://evil.example"},
        {"Host": "evil.example"},
        {"Sec-Fetch-Site": "cross-site"},
    ):
        assert page("/character", {"beard": 1}, **headers)[0] == 403
        assert page("/start", **headers)[0] == 403
    assert page.studio.character == LOOKS["you"]
    assert page("/character", {"beard": 1}, Origin=f"http://localhost:{page.port}")[0] == 200


def test_wrong_requests_get_a_plain_answer_and_change_nothing(page):
    for body in (b"{", b"[]", {"nose": 1}, {"beard": "x"}, b" " * 20_000):
        assert page("/character", body)[0] == 400
    assert page("/nothing")[0] == 404 and page("/nothing", {})[0] == 404
    assert page.studio.character == LOOKS["you"]


def wait_for(test):
    end = time.monotonic() + 8
    while not test() and time.monotonic() < end:
        time.sleep(0.02)
    assert test()


def test_no_face_and_a_lost_camera_are_said_and_it_goes_on(page):
    wait_for(lambda: page("/status")[1]["face"])
    page.camera.now = (True, np.zeros((720, 1280, 3), np.uint8))
    wait_for(lambda: not page("/status")[1]["face"])
    page.camera.now = (False, None)
    wait_for(lambda: "camera stopped" in page("/status")[1]["error"])
    page.camera.now = RuntimeError("odd")
    wait_for(lambda: "odd" in page("/status")[1]["error"])
    page.camera.now = (True, drawn_face())
    wait_for(lambda: page("/status")[1]["face"] and not page("/status")[1]["error"])


def test_the_stop_button_ends_the_server(page):
    assert page("/stop", {})[0] == 200
    page.threads[1].join(timeout=5)
    assert not page.threads[1].is_alive()


def test_a_photo_works_like_a_camera(tmp_path):
    photo = tmp_path / "before.png"
    photo.write_bytes(cv2.imencode(".png", drawn_face())[1].tobytes())
    read = character_screen.from_photo(photo)
    assert read()[0] and (read()[1] == drawn_face()).all()
    photo.write_bytes(b"no picture")
    with pytest.raises(OSError, match="isn't a picture"):
        character_screen.from_photo(photo)
