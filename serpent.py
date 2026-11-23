import json
import os
import random

import pygame
from pygame.math import Vector2
from pygame.locals import (
    K_UP,
    K_DOWN,
    K_LEFT,
    K_RIGHT,
    K_ESCAPE,
    K_SPACE,
    K_RETURN,
    K_KP_ENTER,
    K_p,
    K_r,
    K_m,
    K_1,
    K_2,
    K_3,
    KEYDOWN,
    QUIT,
    USEREVENT,
)

pygame.init()
try:
    pygame.mixer.init()
    AUDIO = True
except pygame.error:
    AUDIO = False

# ----- settings -----
WIDTH = 720
HEIGHT = 480
cell_size = 40
COLS = WIDTH // cell_size  # 18
ROWS = HEIGHT // cell_size  # 12

START_INTERVAL = 150  # ms per move at the beginning
MIN_INTERVAL = 70  # fastest the game can get
SPEED_STEP = 10  # ms removed at every speed-up
APPLES_PER_SPEEDUP = 3

WHITE = (255, 255, 255)
YELLOW = (255, 230, 80)
LIGHT_BLUE = (135, 206, 250)
GREEN = (175, 215, 70)
DARK_GREEN = (167, 209, 61)
ROCK = (125, 125, 135)
ROCK_EDGE = (80, 80, 92)

MOVE = USEREVENT + 1

# ----- game modes -----
MODES = [
    {
        "id": "classic",
        "name": "Classic",
        "desc": "Hit a wall or yourself and it's game over.",
        "wrap": False,
        "obstacles": False,
    },
    {
        "id": "torus",
        "name": "Torus (wrap-around)",
        "desc": "Edges wrap to the opposite side. Only your own body can stop you.",
        "wrap": True,
        "obstacles": False,
    },
    {
        "id": "obstacles",
        "name": "Obstacles",
        "desc": "Rocks in the middle of the map, and the walls are still deadly.",
        "wrap": False,
        "obstacles": True,
    },
]

# Rocks
OBSTACLE_CELLS = set()
for _x in range(7, 11):
    for _y in (5, 6):
        OBSTACLE_CELLS.add((_x, _y))
for _y in range(4, 8):
    OBSTACLE_CELLS.add((4, _y))
    OBSTACLE_CELLS.add((13, _y))

screen = pygame.display.set_mode([WIDTH, HEIGHT])
pygame.display.set_caption("Serpent")
clock = pygame.time.Clock()

# ----- paths -----
BASE = os.path.dirname(os.path.abspath(__file__))
SCORES_FILE = os.path.join(BASE, "highscores.json")


def asset(folder, name):
    """Find an asset in BASE/folder/ or, if missing, directly in BASE/.
    Also tolerates spaces vs underscores in the file name."""
    names = [name, name.replace(" ", "_"), name.replace("_", " ")]
    for n in names:
        for path in (os.path.join(BASE, folder, n), os.path.join(BASE, n)):
            if os.path.exists(path):
                return path
    raise FileNotFoundError(f"Asset not found: {folder}/{name}")


def load_image(name):
    return pygame.image.load(asset("assets/images", name)).convert_alpha()


def load_sound(name):
    if not AUDIO:
        return None
    try:
        return pygame.mixer.Sound(asset("sounds", name))
    except (FileNotFoundError, pygame.error):
        return None


# ----- assets -----
IMAGES = {
    name: load_image(f"{name}.png")
    for name in (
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
}
CRUNCH_SOUND = load_sound("crunch.wav")
GAME_OVER_SOUND = load_sound("game_over.wav")
try:
    MUSIC_PATH = asset("assets/sounds", "Snowland Loop.wav")
except FileNotFoundError:
    MUSIC_PATH = None


def play(sound):
    if sound:
        sound.play()


def start_music():
    if AUDIO and MUSIC_PATH:
        pygame.mixer.music.load(MUSIC_PATH)
        pygame.mixer.music.play(loops=-1)


# ----- text -----
font_name = pygame.font.match_font("arial")
_fonts = {}


def get_font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(font_name, size)
    return _fonts[size]


def draw_text(surf, text, size, x, y, color=WHITE):
    text_surface = get_font(size).render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.midbottom = (x, y)
    surf.blit(text_surface, text_rect)


def draw_score(surf, text, size, x, y):
    text_surface = get_font(size).render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.bottomleft = (x, y)
    surf.blit(text_surface, text_rect)


def draw_score_right(surf, text, size, x, y):
    text_surface = get_font(size).render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.bottomright = (x, y)
    surf.blit(text_surface, text_rect)


# ----- highscores -----
def _clean_scores(values):
    try:
        scores = [int(v) for v in values][:3]
    except (ValueError, TypeError):
        scores = []
    return scores + [0] * (3 - len(scores))


def load_highscores():
    result = {mode["id"]: [0, 0, 0] for mode in MODES}
    try:
        with open(SCORES_FILE, "r") as f:
            entry = json.load(f)[0]
        for mode in MODES:
            result[mode["id"]] = _clean_scores(entry.get(mode["id"], []))
    except (OSError, ValueError, IndexError, KeyError, TypeError, AttributeError):
        pass
    return result


def save_highscores(highscores):
    try:
        with open(SCORES_FILE, "w") as f:
            json.dump([highscores], f)
    except OSError:
        pass


# ----- helpers -----
def random_fruit(snake_body, blocked=()):
    """Random free cell: not on the snake and not on a rock."""
    occupied = set((int(b.x), int(b.y)) for b in snake_body)
    occupied = occupied | set(blocked)
    free = [
        Vector2(x, y)
        for x in range(COLS)
        for y in range(ROWS)
        if (x, y) not in occupied
    ]
    return random.choice(free) if free else None


def step(a, b):
    """Unit vector pointing from cell a to the neighbouring cell b."""
    d = b - a
    if d.x > 1:
        d.x -= COLS
    elif d.x < -1:
        d.x += COLS
    if d.y > 1:
        d.y -= ROWS
    elif d.y < -1:
        d.y += ROWS
    return d


def draw_grass():
    screen.fill(GREEN)
    for row in range(ROWS):
        for col in range(COLS):
            if (row + col) % 2 == 0:
                pygame.draw.rect(
                    screen,
                    DARK_GREEN,
                    pygame.Rect(col * cell_size, row * cell_size, cell_size, cell_size),
                )


def draw_obstacles():
    for col, row in OBSTACLE_CELLS:
        rect = pygame.Rect(col * cell_size, row * cell_size, cell_size, cell_size)
        rect = rect.inflate(-4, -4)
        pygame.draw.rect(screen, ROCK, rect, border_radius=8)
        pygame.draw.rect(screen, ROCK_EDGE, rect, width=3, border_radius=8)


# ----- snake -----
class Snake:
    def __init__(self, wrap=False):
        self.wrap = wrap
        self.body = [Vector2(7, 2), Vector2(6, 2), Vector2(5, 2), Vector2(4, 2)]
        self.direction = Vector2(1, 0)
        self.queue = []
        self.new_element = False
        self.head = IMAGES["head_right"]
        self.tail = IMAGES["tail_right"]

    def turn(self, new_dir):
        last = self.queue[-1] if self.queue else self.direction
        if new_dir != last and new_dir != -last and len(self.queue) < 2:
            self.queue.append(new_dir)

    def update_head(self):
        relation = step(self.body[0], self.body[1])
        if relation == Vector2(1, 0):
            self.head = IMAGES["head_left"]
        elif relation == Vector2(-1, 0):
            self.head = IMAGES["head_right"]
        elif relation == Vector2(0, 1):
            self.head = IMAGES["head_up"]
        elif relation == Vector2(0, -1):
            self.head = IMAGES["head_down"]

    def update_tail(self):
        relation = step(self.body[-1], self.body[-2])
        if relation == Vector2(1, 0):
            self.tail = IMAGES["tail_left"]
        elif relation == Vector2(-1, 0):
            self.tail = IMAGES["tail_right"]
        elif relation == Vector2(0, 1):
            self.tail = IMAGES["tail_up"]
        elif relation == Vector2(0, -1):
            self.tail = IMAGES["tail_down"]

    def draw(self):
        self.update_head()
        self.update_tail()

        for index, element in enumerate(self.body):
            rect = pygame.Rect(
                int(element.x * cell_size),
                int(element.y * cell_size),
                cell_size,
                cell_size,
            )

            if index == 0:
                screen.blit(self.head, rect)
            elif index == len(self.body) - 1:
                screen.blit(self.tail, rect)
            else:
                prev_el = step(element, self.body[index + 1])
                next_el = step(element, self.body[index - 1])
                if prev_el.x == next_el.x:
                    screen.blit(IMAGES["body_vertical"], rect)
                elif prev_el.y == next_el.y:
                    screen.blit(IMAGES["body_horizontal"], rect)
                else:
                    if (prev_el.x == 1 and next_el.y == 1) or (
                        prev_el.y == 1 and next_el.x == 1
                    ):
                        screen.blit(IMAGES["body_ES"], rect)
                    if (prev_el.x == 1 and next_el.y == -1) or (
                        prev_el.y == -1 and next_el.x == 1
                    ):
                        screen.blit(IMAGES["body_NE"], rect)
                    if (prev_el.x == -1 and next_el.y == -1) or (
                        prev_el.y == -1 and next_el.x == -1
                    ):
                        screen.blit(IMAGES["body_WN"], rect)
                    if (prev_el.x == -1 and next_el.y == 1) or (
                        prev_el.y == 1 and next_el.x == -1
                    ):
                        screen.blit(IMAGES["body_SW"], rect)

    def move(self):
        if self.queue:
            self.direction = self.queue.pop(0)
        new_head = self.body[0] + self.direction
        if self.wrap:
            new_head = Vector2(new_head.x % COLS, new_head.y % ROWS)
        if self.new_element:
            self.body = [new_head] + self.body
            self.new_element = False
        else:
            self.body = [new_head] + self.body[:-1]

    def add_block(self):
        self.new_element = True

    def hit_wall(self):
        if self.wrap:
            return False
        head = self.body[0]
        return not (0 <= head.x < COLS and 0 <= head.y < ROWS)

    def hit_self(self):
        return self.body[0] in self.body[1:]


# ----- game state -----
class Game:
    MENU, PLAYING, PAUSED, GAME_OVER = "menu", "playing", "paused", "game_over"

    def __init__(self):
        self.highscores = load_highscores()
        self.state = Game.MENU
        self.selected = 0
        self.mode = MODES[0]
        self.snake = None
        self.fruit = None
        self.score = 0
        self.apples = 0
        self.interval = START_INTERVAL
        self.new_record = False

    @property
    def blocked(self):
        return OBSTACLE_CELLS if self.mode["obstacles"] else set()

    # -- state transitions --
    def start(self, mode_index=None):
        if mode_index is not None:
            self.selected = mode_index
        self.mode = MODES[self.selected]
        self.snake = Snake(wrap=self.mode["wrap"])
        self.fruit = random_fruit(self.snake.body, self.blocked)
        self.score = 0
        self.apples = 0
        self.interval = START_INTERVAL
        self.new_record = False
        self.state = Game.PLAYING
        pygame.time.set_timer(MOVE, self.interval)
        start_music()

    def pause(self):
        self.state = Game.PAUSED
        pygame.time.set_timer(MOVE, 0)
        if AUDIO:
            pygame.mixer.music.pause()

    def resume(self):
        self.state = Game.PLAYING
        pygame.time.set_timer(MOVE, self.interval)
        if AUDIO:
            pygame.mixer.music.unpause()

    def end(self):
        self.state = Game.GAME_OVER
        pygame.time.set_timer(MOVE, 0)
        if AUDIO:
            pygame.mixer.music.stop()
        play(GAME_OVER_SOUND)

        scores = self.highscores[self.mode["id"]]
        self.new_record = self.score > 0 and self.score > scores[0]
        self.highscores[self.mode["id"]] = sorted(scores + [self.score], reverse=True)[
            :3
        ]
        save_highscores(self.highscores)

    # -- game logic --
    def tick(self):
        """One snake step (called by the MOVE timer)."""
        snake = self.snake
        snake.move()

        head_cell = (int(snake.body[0].x), int(snake.body[0].y))
        if snake.hit_wall() or snake.hit_self() or head_cell in self.blocked:
            self.end()
            return

        if self.fruit is not None and snake.body[0] == self.fruit:
            snake.add_block()
            self.score += 10
            self.apples += 1
            play(CRUNCH_SOUND)
            self.fruit = random_fruit(snake.body, self.blocked)
            self.speed_up()

        if self.fruit is None:
            self.end()

    def speed_up(self):
        if self.apples % APPLES_PER_SPEEDUP == 0 and self.interval > MIN_INTERVAL:
            self.interval = max(MIN_INTERVAL, self.interval - SPEED_STEP)
            pygame.time.set_timer(MOVE, self.interval)

    # -- events --
    def handle_event(self, event):
        """Returns False when the game should quit."""
        if event.type == QUIT:
            return False

        if event.type == MOVE and self.state == Game.PLAYING:
            self.tick()

        if event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                return False

            if self.state == Game.MENU:
                if event.key == K_UP:
                    self.selected = (self.selected - 1) % len(MODES)
                elif event.key == K_DOWN:
                    self.selected = (self.selected + 1) % len(MODES)
                elif event.key == K_1:
                    self.start(0)
                elif event.key == K_2:
                    self.start(1)
                elif event.key == K_3:
                    self.start(2)
                elif event.key in (K_RETURN, K_KP_ENTER, K_SPACE):
                    self.start()

            elif self.state == Game.PLAYING:
                if event.key in (K_p, K_SPACE):
                    self.pause()
                elif event.key == K_UP:
                    self.snake.turn(Vector2(0, -1))
                elif event.key == K_DOWN:
                    self.snake.turn(Vector2(0, 1))
                elif event.key == K_LEFT:
                    self.snake.turn(Vector2(-1, 0))
                elif event.key == K_RIGHT:
                    self.snake.turn(Vector2(1, 0))

            elif self.state == Game.PAUSED:
                if event.key in (K_p, K_SPACE):
                    self.resume()

            elif self.state == Game.GAME_OVER:
                if event.key == K_r:
                    self.start()
                elif event.key == K_m:
                    self.state = Game.MENU
        return True

    # -- drawing --
    def draw_menu(self):
        screen.fill(LIGHT_BLUE)
        draw_text(screen, "Serpent", 64, WIDTH / 2, HEIGHT / 5)
        for i, mode in enumerate(MODES):
            y = 195 + 48 * i
            if i == self.selected:
                draw_text(
                    screen, f"> {i + 1}. {mode['name']} <", 30, WIDTH / 2, y, YELLOW
                )
            else:
                draw_text(screen, f"{i + 1}. {mode['name']}", 30, WIDTH / 2, y)
        draw_text(screen, MODES[self.selected]["desc"], 18, WIDTH / 2, 365)
        draw_text(
            screen,
            "Up/Down to choose, Enter to start (or press 1-3).",
            17,
            WIDTH / 2,
            410,
        )
        draw_text(
            screen,
            "Arrow keys to move, P / Space to pause, Esc to quit.",
            17,
            WIDTH / 2,
            440,
        )

    def draw_game_over(self):
        screen.fill(LIGHT_BLUE)
        draw_text(
            screen, f"Your score is: {self.score}", 48, WIDTH / 2, HEIGHT / 6 + 20
        )
        if self.new_record:
            draw_text(screen, "New high score!", 28, WIDTH / 2, HEIGHT / 6 + 60)
        draw_text(
            screen,
            f"Highscores - {self.mode['name']}",
            34,
            WIDTH / 2,
            2 * HEIGHT / 5 + 20,
        )
        for i, value in enumerate(self.highscores[self.mode["id"]]):
            draw_text(
                screen,
                f"{i + 1}. {value}",
                36,
                WIDTH / 2,
                2 * HEIGHT / 5 + 20 + 45 * (i + 1),
            )
        draw_text(
            screen,
            "R: play again    M: menu    Esc: quit",
            20,
            WIDTH / 2,
            HEIGHT - 20,
        )

    def draw_playfield(self):
        draw_grass()
        if self.mode["obstacles"]:
            draw_obstacles()
        self.snake.draw()
        if self.fruit is not None:
            screen.blit(
                IMAGES["apple"],
                pygame.Rect(
                    self.fruit.x * cell_size,
                    self.fruit.y * cell_size,
                    cell_size,
                    cell_size,
                ),
            )
        best = max(self.highscores[self.mode["id"]][0], self.score)
        draw_score(screen, f"Score: {self.score}", 20, 5, 25)
        draw_score_right(screen, f"Best: {best}", 20, WIDTH - 5, 25)

        if self.state == Game.PAUSED:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 110))
            screen.blit(overlay, (0, 0))
            draw_text(screen, "Paused", 64, WIDTH / 2, HEIGHT / 2)
            draw_text(
                screen, "Press P or Space to resume.", 22, WIDTH / 2, HEIGHT / 2 + 40
            )

    def draw(self):
        if self.state == Game.MENU:
            self.draw_menu()
        elif self.state == Game.GAME_OVER:
            self.draw_game_over()
        else:
            self.draw_playfield()
        pygame.display.flip()


# ----- main loop -----
def main():
    game = Game()
    running = True
    while running:
        for event in pygame.event.get():
            if not game.handle_event(event):
                running = False
        game.draw()
        clock.tick(60)

    if AUDIO:
        pygame.mixer.music.stop()
        pygame.mixer.quit()
    pygame.quit()


if __name__ == "__main__":
    main()
