"""Presque: change your own face in a live picture. The name is French for "almost"."""

from presque.face import FaceFinder
from presque.looks import LOOKS, Character, change
from presque.mask import draw_mask
from presque.photo import Photographer
from presque.steady import ShiverMeter, Steady

__all__ = ["LOOKS", "Character", "FaceFinder", "Photographer", "ShiverMeter", "Steady", "change", "draw_mask"]
