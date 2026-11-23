"""Loading and playing of images and sounds."""

import pygame

from .settings import IMAGES_DIR, SOUNDS_DIR

IMAGE_NAMES = (
    "head_up",
    "head_down",
    "head_left",
    "head_right",
    "tail_up",
    "tail_down",
    "tail_left",
    "tail_right",
    "body_vertical",
    "body_horizontal",
    "body_NE",
    "body_ES",
    "body_SW",
    "body_WN",
    "apple",
)

MUSIC_FILE = "Snowland Loop.wav"
CRUNCH_FILE = "crunch.wav"
GAME_OVER_FILE = "game_over.wav"


class Assets:
    def __init__(self, audio):
        self.audio = audio

        self.images = {
            name: pygame.image.load(str(IMAGES_DIR / f"{name}.png")).convert_alpha()
            for name in IMAGE_NAMES
        }

        self._crunch = self._load_sound(CRUNCH_FILE)
        self._game_over = self._load_sound(GAME_OVER_FILE)

        music = SOUNDS_DIR / MUSIC_FILE
        self._music_path = str(music) if music.exists() else None

    def _load_sound(self, filename):
        if not self.audio:
            return None
        try:
            return pygame.mixer.Sound(str(SOUNDS_DIR / filename))
        except (FileNotFoundError, pygame.error):
            return None

    # -- sound effects --
    def play_crunch(self):
        if self._crunch:
            self._crunch.play()

    def play_game_over(self):
        if self._game_over:
            self._game_over.play()

    # -- music --
    def start_music(self):
        if self.audio and self._music_path:
            pygame.mixer.music.load(self._music_path)
            pygame.mixer.music.play(loops=-1)

    def pause_music(self):
        if self.audio:
            pygame.mixer.music.pause()

    def unpause_music(self):
        if self.audio:
            pygame.mixer.music.unpause()

    def stop_music(self):
        if self.audio:
            pygame.mixer.music.stop()
