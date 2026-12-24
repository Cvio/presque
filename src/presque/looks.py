"""Change a face in a picture, one ingredient at a time, as on a character screen in a game.

It works on the picture itself, like makeup. It needs no other photo. A photo and a live
picture are the same to it. "Older" and "younger" are only ready-made mixtures.

It works in "Lab" colors. There, one number is how light a spot is (0 is black and 255 is
white), and two more are its color. So we can turn a beard gray without making it darker.
"""

from dataclasses import asdict, dataclass, fields

import cv2
import numpy as np

from presque.parts import Parts
from presque.photo import OUTLINE
from presque.surface import TRIANGLES, facing

LEFT, RIGHT = 234, 454
LIPS = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
INSIDE_LIPS = [
    78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95,
]  # fmt: skip
BROWS = (
    [70, 63, 105, 66, 107, 55, 65, 52, 53, 46],
    [300, 293, 334, 296, 336, 285, 295, 282, 283, 276],
)
EYE_EDGES = (
    [33, 246, 161, 160, 159, 158, 157, 173, 133, 155, 154, 153, 145, 144, 163, 7],
    [263, 466, 388, 387, 386, 385, 384, 398, 362, 382, 381, 380, 374, 373, 390, 249],
)
# Where a beard can grow: along the jaw, and back over the cheeks and under the nose.
JAW = [
    93, 132, 58, 172, 136, 150, 149, 176, 148, 152, 377, 400, 378, 379, 365, 397, 288, 361, 323,
]  # fmt: skip
ABOVE_BEARD = [401, 411, 426, 423, 326, 2, 97, 203, 206, 187, 177]

# The lines that come with age. Each one goes from point to point. A place between two
# points is written as (one, other, how far). The numbers after it: how strong, how wide.
_FOREHEAD = (
    [103, 67, 109, 10, 338, 297, 332],
    [104, 69, 108, 151, 337, 299, 333],
    [105, 66, 107, 9, 336, 296, 334],
)
_LOW = list(zip(_FOREHEAD[1], _FOREHEAD[2], [0.35] * 7))
_ONE_SIDE = [
    ([(129, 203, 0.6), 203, 206, 216, (216, 212, 0.6)], 1.0, 1.3),  # From nose to mouth.
    ([(57, 212, 0.35), 202, (204, 210, 0.3), (211, 169, 0.2)], 0.7, 1.2),  # Below the mouth.
    ([(244, 233, 0.5), 232, 231, 230, 229, 228, 31], 0.55, 1.2),  # Under the eye.
    ([(128, 121, 0.5), 120, 119, 118, (117, 118, 0.4)], 0.5, 1.6),  # The bag below that.
    ([(130, 226, 0.7), 35, (143, 156, 0.5)], 0.6, 0.8),  # Three next to the eye.
    ([(130, 226, 0.8), (35, 143, 0.5), 34], 0.65, 0.8),
    ([(130, 31, 0.6), (31, 111, 0.6), (116, 111, 0.4)], 0.55, 0.8),
    ([(107, 9, 0.35), (108, 9, 0.7), (108, 151, 0.35)], 0.55, 1.0),  # The frown.
]
_OTHER_SIDE = {
    129: 358, 203: 423, 206: 426, 216: 436, 212: 432, 57: 287, 202: 422, 204: 424, 210: 430,
    211: 431, 169: 394, 244: 464, 233: 453, 232: 452, 231: 451, 230: 450, 229: 449, 228: 448,
    31: 261, 128: 357, 121: 350, 120: 349, 119: 348, 118: 347, 117: 346, 130: 359, 226: 446,
    35: 265, 143: 372, 156: 383, 34: 264, 111: 340, 116: 345, 107: 336, 9: 9, 108: 337, 151: 151,
}  # fmt: skip


def _mirrored(place):
    if isinstance(place, tuple):
        return (_OTHER_SIDE[place[0]], _OTHER_SIDE[place[1]], place[2])
    return _OTHER_SIDE[place]


LINES = [
    (list(_FOREHEAD[0]), 0.55, 1.2),
    (list(_FOREHEAD[1]), 0.75, 1.2),
    (_LOW, 0.6, 1.1),
    *_ONE_SIDE,
    *[([_mirrored(place) for place in line], strong, wide) for line, strong, wide in _ONE_SIDE],
]


# The part of the face around the eyes where a tired shadow, or eye shadow, goes.
UNDER_EYES = (
    [33, 7, 163, 144, 145, 153, 154, 155, 133, 233, 232, 231, 230, 229, 228, 31],
    [263, 249, 390, 373, 374, 380, 381, 382, 362, 453, 452, 451, 450, 449, 448, 261],
)
LIDS = (
    [33, 246, 161, 160, 159, 158, 157, 173, 133, 56, 28, 27, 29, 30, 247, 226],
    [263, 466, 388, 387, 386, 385, 384, 398, 362, 286, 258, 257, 259, 260, 467, 446],
)
CHEEKS = (205, 425)


def _spots() -> tuple[np.ndarray, ...]:
    """Choose the places of the freckles once, so that they are always the same."""
    random = np.random.default_rng(7)
    middle = [4, 5, 195, 50, 101, 36, 205, 118, 280, 330, 266, 425, 347, 6]
    near = np.flatnonzero(np.isin(TRIANGLES, middle).any(axis=1))
    triangle = random.choice(near, 130)
    place = random.dirichlet((1, 1, 1), 130)
    return triangle, place, random.uniform(0.004, 0.0085, 130), random.uniform(0.35, 1.0, 130)


_SPOT_TRIANGLE, _SPOT_PLACE, _SPOT_SIZE, _SPOT_POWER = _spots()


ENOUGH = 180  # Pixels. A wider face is worked on as a smaller copy.


class _Face:
    """The part of a picture with the face, in Lab colors, and where things are in it."""

    def __init__(self, picture: np.ndarray, points: np.ndarray, parts: Parts | None) -> None:
        height, width = picture.shape[:2]
        flat = points[:, :2]
        self.size = max(float(np.linalg.norm(flat[RIGHT] - flat[LEFT])), 20.0)
        low = np.floor(flat.min(axis=0) - (0.4 * self.size, 0.7 * self.size)).astype(int)
        high = np.ceil(flat.max(axis=0) + (0.4 * self.size, 0.6 * self.size)).astype(int)
        self.x, self.y = np.clip(low, 0, (width - 2, height - 2))
        self.x2, self.y2 = np.clip(high, (self.x + 2, self.y + 2), (width, height))
        part = picture[self.y : self.y2, self.x : self.x2]
        # Only the change is worked out on the small copy. `put_back` adds it to the sharp
        # original. So a face close to the camera isn't slow, and keeps its detail.
        scale = min(ENOUGH / self.size, 1.0)
        small = part
        if scale < 1:
            tall, wide = (max(round(side * scale), 2) for side in part.shape[:2])
            small = cv2.resize(part, (wide, tall), interpolation=cv2.INTER_AREA)
        self.size *= scale
        self.points = (flat - (self.x, self.y)) * scale
        toward = facing(points)
        self.seen = np.clip(toward / 0.35, 0, 1)
        self.hidden = np.clip(-toward / 0.3, 0, 1)[:, None]
        self.lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)
        self.shape = small.shape[:2]
        # Where the face with its beard is, and the hair. None if nobody looked.
        self.whole = self.head_hair = None
        if parts and parts.found_the_face():
            self.whole = parts.layer("face", self.points, self.shape)
            self.head_hair = parts.layer("hair", self.points, self.shape)

    def blur(self, layer: np.ndarray, share: float) -> np.ndarray:
        """Blur by a share of the face's width, so that near and far faces look the same."""
        reach = max(share * self.size, 0.3)
        smaller = int(reach / 2.5)
        if smaller < 2:
            return cv2.GaussianBlur(layer, (0, 0), reach)
        # A wide blur has no detail left. So do it on a small copy, which is much faster.
        height, width = layer.shape
        size = (max(width // smaller, 1), max(height // smaller, 1))
        small = cv2.resize(layer, size, interpolation=cv2.INTER_AREA)
        small = cv2.GaussianBlur(small, (0, 0), reach / smaller)
        return cv2.resize(small, (width, height), interpolation=cv2.INTER_LINEAR)

    def area(self, *shapes, soft: float = 0.02, grow: float = 1.0) -> np.ndarray:
        """1 inside of the shapes, 0 outside, and soft in between."""
        layer = np.zeros(self.shape, np.uint8)
        for shape in shapes:
            corners = self.points[shape] if not isinstance(shape, np.ndarray) else shape
            middle = corners.mean(axis=0)
            corners = middle + (corners - middle) * grow
            cv2.fillPoly(layer, [np.rint(corners * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        return self.blur(layer.astype(np.float32) / 255, soft)

    def skin(self) -> np.ndarray:
        """The skin, without eyes, lips, and eyebrows. It goes up to the top of the head."""
        chin, up = self.points[152], self.points[10] - self.points[152]
        edge = self.points[OUTLINE].copy()
        # The outline ends in the middle of the forehead. So pull its upper part up.
        share = np.clip(((edge - chin) @ up) / (up @ up) - 0.6, 0, 0.4) / 0.4
        edge += share[:, None] * up * 0.22
        holes = self.area(*EYE_EDGES, soft=0.012, grow=1.25) + self.area(LIPS, soft=0.012)
        skin = self.area(edge, soft=0.03) * np.clip(1 - holes - self.brows(), 0, 1)
        return skin if self.whole is None else skin * self.whole

    def brows(self) -> np.ndarray:
        return self.area(*BROWS, soft=0.015, grow=1.15)

    def beard(self) -> np.ndarray:
        """Where a beard can grow, if there is one or not."""
        nose, down = self.points[2], self.points[152] - self.points[2]
        jaw = self.points[JAW]
        low = np.clip(((jaw - nose) @ down) / (down @ down), 0, 1)[:, None]
        if self.whole is None:
            # A beard is longer at the chin. At the sides, stay away from the clothes.
            jaw = nose + (jaw - nose) * (0.95 + 0.14 * low**3)
        else:
            # Go far over the jaw. The clothes and the neck are cut off below.
            jaw = nose + (jaw - nose) * (1.02 + 0.4 * low)
        above = self.points[ABOVE_BEARD]
        if self.whole is not None:
            # On a turned head, the far edge is behind the mouth. So push it out, past the
            # face. What isn't face there is cut off too.
            across = np.array([down[1], -down[0]]) / max(float(np.linalg.norm(down)), 1.0)
            far, near = (LEFT, RIGHT) if self.hidden[LEFT] > self.hidden[RIGHT] else (RIGHT, LEFT)
            out = np.sign((self.points[far] - self.points[near]) @ across) * across
            jaw = jaw + self.hidden[JAW] * out * 0.4 * self.size
            above = above + self.hidden[ABOVE_BEARD] * out * 0.4 * self.size
        shape = np.concatenate([jaw, above])
        beard = self.area(shape, soft=0.02) * (1 - self.area(LIPS, soft=0.012))
        return beard if self.whole is None else beard * self.whole

    def skin_color(self) -> np.ndarray:
        """The usual color of this person's skin, in this light."""
        places = self.points[[50, 280, 101, 330, 151, 4, 205, 425]]
        reach = max(int(0.03 * self.size), 1)
        found = []
        for x, y in np.rint(places).astype(int):
            spot = self.lab[max(y - reach, 0) : y + reach + 1, max(x - reach, 0) : x + reach + 1]
            if spot.size:
                found.append(np.median(spot.reshape(-1, 3), axis=0))
        return np.median(found, axis=0) if found else np.array([160, 140, 140], np.float32)

    def hair(self, where: np.ndarray, skin_light: float, start: float) -> np.ndarray:
        """How much each spot is hair: darker than the skin, inside of `where`."""
        light = self.blur(self.lab[..., 0], 0.006)
        return where * np.clip((start * skin_light - light) / (0.3 * skin_light), 0, 1)

    def lines(self) -> tuple[np.ndarray, np.ndarray]:
        """The lines of age: the dark fold, and the light edge right below it."""
        dark = np.zeros(self.shape, np.float32)
        light = np.zeros(self.shape, np.float32)
        for number, (line, strong, wide) in enumerate(LINES):
            corners, seen = [], []
            for place in line:
                a, b, share = place if isinstance(place, tuple) else (place, place, 0.0)
                corners.append(self.points[a] * (1 - share) + self.points[b] * share)
                seen.append(min(self.seen[a], self.seen[b]))
            curve, there = _curve(np.array(corners), np.array(seen))
            # Strong in the middle, and nothing at the ends.
            along = np.linspace(0, 1, len(curve))
            power = strong * there * np.clip(np.minimum(along, 1 - along) / 0.3, 0, 1) ** 0.7
            # Real lines are never the same all the way. Each one gets its own pattern.
            power = power * (0.72 + 0.28 * np.sin(17 * along + 2.4 * number + 3 * np.sin(5 * along)))
            sway = 0.004 * self.size * np.sin(11 * along + 1.7 * number)
            curve = curve + np.stack([np.zeros_like(sway), sway], axis=1)
            for layer, down in ((dark, 0.0), (light, 0.016)):
                _draw(layer, curve + (0, down * self.size), power, wide * 0.011 * self.size)
        return self.blur(dark, 0.0045), self.blur(light, 0.009)

    def freckles(self) -> np.ndarray:
        """Small spots on the nose and the cheeks. They stay at their place on the skin."""
        layer = np.zeros(self.shape, np.float32)
        three = TRIANGLES[_SPOT_TRIANGLE]
        places = np.einsum("nk,nkd->nd", _SPOT_PLACE, self.points[three])
        there = self.seen[three].min(axis=1) * _SPOT_POWER
        for (x, y), size, power in zip(places, _SPOT_SIZE * self.size, there):
            place = (int(np.rint(x * 16)), int(np.rint(y * 16)))
            radius = max(int(size * 16), 8)
            cv2.circle(layer, place, radius, float(power), -1, cv2.LINE_AA, 4)
        return self.blur(layer, 0.005)

    def put_back(self, picture: np.ndarray, lab: np.ndarray) -> np.ndarray:
        done = picture.copy()
        part = done[self.y : self.y2, self.x : self.x2]
        if lab.shape != part.shape:
            more = cv2.resize(lab - self.lab, part.shape[1::-1], interpolation=cv2.INTER_LINEAR)
            lab = cv2.add(cv2.cvtColor(part, cv2.COLOR_BGR2LAB).astype(np.float32), more)
        # This rounds, and keeps every number between 0 and 255.
        part[:] = cv2.cvtColor(cv2.convertScaleAbs(np.maximum(lab, 0)), cv2.COLOR_LAB2BGR)
        return done


def _curve(corners: np.ndarray, seen: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """A smooth curve through the corners."""
    at = np.arange(len(corners))
    fine = np.linspace(0, len(corners) - 1, 8 * len(corners))
    curve = np.stack([np.interp(fine, at, corners[:, axis]) for axis in (0, 1)], axis=1)
    # Round off the corners: the mean of the neighbors, with the ends kept.
    wide = np.pad(curve, ((4, 4), (0, 0)), mode="edge")
    smooth = np.stack([np.convolve(wide[:, axis], np.ones(9) / 9, "valid") for axis in (0, 1)], 1)
    return smooth, np.interp(fine, at, seen)


def _draw(layer: np.ndarray, curve: np.ndarray, power: np.ndarray, width: float) -> None:
    """Draw a curve that is weaker where the power is lower."""
    thick = max(round(width), 1)
    thin = min(width / thick, 1.0)
    places = np.rint(curve * 16).astype(int)
    for number in range(len(curve) - 1):
        value = float(thin * (power[number] + power[number + 1]) / 2)
        if value > 0.01:
            cv2.line(
                layer, tuple(map(int, places[number])), tuple(map(int, places[number + 1])),
                value, thick, cv2.LINE_8, 4,
            )  # fmt: skip


@dataclass(frozen=True)
class Character:
    """All ingredients. 0 is always the real you.

    The first six go both ways, from -1 to 1. The rest go from 0 to 1.
    """

    hair: float = 0.0  # Darker, or gray.
    beard: float = 0.0  # The same.
    eyebrows: float = 0.0  # Darker, or gray.
    lines: float = 0.0  # Smooth, or deep.
    eyes: float = 0.0  # Awake, or tired.
    skin: float = 0.0  # Fresh, or pale.
    freckles: float = 0.0
    lipstick: float = 0.0
    lip_color: str = "#b3243c"
    eye_shadow: float = 0.0
    eye_color: str = "#4a5fa8"
    blush: float = 0.0

    @classmethod
    def read(cls, values: dict) -> "Character":
        """Make one from a file or a page. Numbers that are too large are cut to the limit.

        Raises ValueError, in plain words, for anything that isn't right.
        """
        known = {field.name for field in fields(cls)}
        if not isinstance(values, dict) or set(values) - known:
            raise ValueError("This isn't a character that I know.")
        checked = {}
        for name, value in values.items():
            if name.endswith("_color"):
                checked[name] = "#%02x%02x%02x" % _rgb(value)
                continue
            if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
                raise ValueError(f"{name} must be a number.")
            checked[name] = float(min(max(value, -1.0 if name in BOTH_WAYS else 0.0), 1.0))
        return cls(**checked)

    def as_dict(self) -> dict:
        return asdict(self)


BOTH_WAYS = ("hair", "beard", "eyebrows", "lines", "eyes", "skin")

LOOKS = {
    "you": Character(),
    "younger": Character(hair=-0.6, beard=-0.8, eyebrows=-0.7, lines=-1.0, eyes=-1.0, skin=-1.0),
    "older": Character(hair=0.9, beard=1.0, eyebrows=0.9, lines=0.8, eyes=0.8, skin=0.9),
    "star": Character(
        eyebrows=-0.7, lines=-0.9, eyes=-0.8, skin=-0.6, lipstick=0.85, eye_shadow=0.8, blush=0.6
    ),
}


def _rgb(color: str) -> tuple[int, int, int]:
    text = color[1:] if isinstance(color, str) and color.startswith("#") else ""
    if len(text) != 6 or any(letter not in "0123456789abcdefABCDEF" for letter in text):
        raise ValueError("A color must look like #b3243c.")
    return tuple(int(text[i : i + 2], 16) for i in (0, 2, 4))


def _lab(color: str) -> np.ndarray:
    red, green, blue = _rgb(color)
    one = np.array([[[blue, green, red]]], np.uint8)
    return cv2.cvtColor(one, cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)


def change(
    picture: np.ndarray, points: np.ndarray, character: Character, parts: Parts | None = None
) -> np.ndarray:
    """Return the picture with the character's face. The original stays as it is.

    points: from FaceFinder, best calmed by Steady.
    parts: from PartFinder or LiveParts. Without it, the edge of a beard is a guess, and the
        hair on the head can't be changed.
    """
    if character == LOOKS["you"]:
        return picture.copy()
    face = _Face(picture, points, parts)
    lab = face.lab.copy()
    light = lab[..., 0]
    color = face.skin_color()
    beard = face.hair(face.beard(), color[0], 0.93)
    brows = face.hair(face.brows(), color[0], 0.97)
    bare = face.skin() * (1 - np.clip(1.5 * beard, 0, 1))
    _lines(face, light, bare, color, character.lines)
    _eyes(face, light, bare, character.eyes)
    _skin(face, lab, bare, character.skin)
    if character.freckles:
        spots = face.freckles() * bare * character.freckles
        for number, more in enumerate((-26, 5, 8)):
            lab[..., number] += more * spots
    if face.head_hair is not None:
        _hair(face, lab, face.head_hair, color[0], character.hair)
    for hair, value in ((beard, character.beard), (brows, character.eyebrows)):
        _hair(face, lab, hair, color[0], value)
    _makeup(face, lab, character)
    return face.put_back(picture, lab)


def _lines(face: _Face, light: np.ndarray, bare: np.ndarray, color: np.ndarray, value: float) -> None:
    if value > 0:
        value *= 1.25
        # The lines that are there already get deeper.
        folds = np.clip(face.blur(light, 0.006) - face.blur(light, 0.035), -30, 6)
        light += 0.9 * value * folds * bare
        dark, edge = face.lines()
        room = 0.35 + 0.65 * bare  # In a beard, they hardly show.
        light += value * (-31 * dark + 13 * edge) * room * (color[0] / 180)
    elif value < 0:
        # Fill the lines, but keep the finest detail. Without it, skin looks like plastic.
        fine = light - face.blur(light, 0.006)
        # On a copy with a face of about 110 pixels. The fine detail comes back below.
        scale = min(110 / face.size, 1.0)
        small = cv2.resize(light, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        small = cv2.bilateralFilter(small, 0, 28, max(0.035 * face.size * scale, 1.0))
        even = cv2.resize(small, light.shape[::-1], interpolation=cv2.INTER_LINEAR)
        filled = np.maximum(even, face.blur(even, 0.03) - 4)
        light += -value * bare * 0.85 * (filled + 0.8 * fine - light)


def _eyes(face: _Face, light: np.ndarray, bare: np.ndarray, value: float) -> None:
    if value:
        light += (-14 if value > 0 else -9) * value * face.area(*UNDER_EYES, soft=0.02) * bare


def _skin(face: _Face, lab: np.ndarray, bare: np.ndarray, value: float) -> None:
    if value > 0:  # Paler, and more yellow.
        lab[..., 1] += value * bare * (-0.24 * (lab[..., 1] - 128))
        lab[..., 2] += value * 2.7 * bare
    elif value < 0:  # The same color everywhere, and a little warmer.
        for number, more in ((1, 2.5), (2, 1.0)):
            layer = lab[..., number]
            layer += -value * bare * (0.6 * (face.blur(layer, 0.05) - layer) + more)


def _hair(face: _Face, lab: np.ndarray, hair: np.ndarray, skin_light: float, value: float) -> None:
    light = lab[..., 0]
    if value > 0:  # No color, and lighter. The single hairs stay.
        strands = np.clip(light - face.blur(light, 0.05), -24, 40)
        light += value * hair * 0.8 * (0.83 * skin_light + 0.9 * strands - 8 - light)
        for number, tint in ((1, 128.0), (2, 126.5)):
            lab[..., number] += value * hair * 0.92 * (tint - lab[..., number])
    elif value < 0:  # Darker, with a little brown.
        light += value * hair * 0.38 * light
        for number, tint in ((1, 131.5), (2, 134.0)):
            lab[..., number] += -value * hair * 0.8 * (tint - lab[..., number])


def _makeup(face: _Face, lab: np.ndarray, character: Character) -> None:
    if character.lipstick:
        teeth = face.area(INSIDE_LIPS, soft=0.006)  # An open mouth stays as it is.
        lips = face.area(LIPS, soft=0.007) * (1 - teeth) * character.lipstick
        wanted = _lab(character.lip_color)
        # Only a part of the lightness, so that the lips keep their shape and their shine.
        usual = max(float((lab[..., 0] * lips).sum() / max(lips.sum(), 1e-3)), 1.0)
        lab[..., 0] += lips * 0.7 * (wanted[0] - usual)
        for number in (1, 2):
            lab[..., number] += lips * 0.85 * (wanted[number] - lab[..., number])
    if character.eye_shadow:
        eyes = face.area(*EYE_EDGES, soft=0.006)
        lids = face.area(*LIDS, soft=0.018) * (1 - eyes) * character.eye_shadow
        wanted = _lab(character.eye_color)
        lab[..., 0] += lids * 0.35 * (wanted[0] - lab[..., 0])
        for number in (1, 2):
            lab[..., number] += lids * 0.7 * (wanted[number] - lab[..., number])
    if character.blush:
        layer = np.zeros(face.shape, np.float32)
        for cheek in CHEEKS:
            x, y = np.rint(face.points[cheek]).astype(int)
            power = float(face.seen[cheek])
            cv2.circle(layer, (int(x), int(y)), max(round(0.09 * face.size), 1), power, -1)
        layer = face.blur(layer, 0.055) * character.blush
        lab[..., 1] += 17 * layer
        lab[..., 2] += 3 * layer
