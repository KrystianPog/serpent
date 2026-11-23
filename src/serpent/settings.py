"""Constants and configuration for Serpent."""

from dataclasses import dataclass
from pathlib import Path

import pygame

# ----- paths -----
PROJECT_ROOT = Path(__file__).resolve().parents[2]
IMAGES_DIR = PROJECT_ROOT / "assets" / "images"
SOUNDS_DIR = PROJECT_ROOT / "assets" / "sounds"
SCORES_FILE = PROJECT_ROOT / "highscores.json"

# ----- screen -----
WIDTH = 720
HEIGHT = 480
CELL_SIZE = 40
COLS = WIDTH // CELL_SIZE  # 18
ROWS = HEIGHT // CELL_SIZE  # 12
FPS = 60

# ----- speed -----
START_INTERVAL = 150  # ms per move at the beginning
MIN_INTERVAL = 70  # fastest the game can get
SPEED_STEP = 10  # ms removed at every speed-up
APPLES_PER_SPEEDUP = 3

# ----- colours -----
WHITE = (255, 255, 255)
YELLOW = (255, 230, 80)
LIGHT_BLUE = (135, 206, 250)
GREEN = (175, 215, 70)
DARK_GREEN = (167, 209, 61)
ROCK = (125, 125, 135)
ROCK_EDGE = (80, 80, 92)

# ----- events -----
MOVE = pygame.USEREVENT + 1


# ----- game modes -----
@dataclass(frozen=True)
class Mode:
    id: str
    name: str
    desc: str
    wrap: bool = False
    obstacles: bool = False


MODES = [
    Mode(
        id="classic",
        name="Classic",
        desc="Hit a wall or yourself and it's game over.",
    ),
    Mode(
        id="torus",
        name="Torus (wrap-around)",
        desc="Edges wrap to the opposite side. Only your own body can stop you.",
        wrap=True,
    ),
    Mode(
        id="obstacles",
        name="Obstacles",
        desc="Rocks in the middle of the map, and the walls are still deadly.",
        obstacles=True,
    ),
]

# Rocks as (column, row) cells: a central bar plus two pillars.
OBSTACLE_CELLS = frozenset(
    [(x, y) for x in range(7, 11) for y in (5, 6)]
    + [(x, y) for x in (4, 13) for y in range(4, 8)]
)
