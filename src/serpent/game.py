"""Game state machine (menu / playing / paused / game over), drawing and main loop."""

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
)

from .assets import Assets
from .highscores import load_highscores, save_highscores
from .settings import (
    APPLES_PER_SPEEDUP,
    CELL_SIZE,
    COLS,
    DARK_GREEN,
    FPS,
    GREEN,
    HEIGHT,
    LIGHT_BLUE,
    MIN_INTERVAL,
    MODES,
    MOVE,
    OBSTACLE_CELLS,
    ROCK,
    ROCK_EDGE,
    ROWS,
    SPEED_STEP,
    START_INTERVAL,
    WHITE,
    WIDTH,
    YELLOW,
)
from .snake import Snake, random_fruit


# ----- text helpers -----
_fonts = {}


def get_font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(pygame.font.match_font("arial"), size)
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


# ----- board helpers -----
def draw_grass(surf):
    surf.fill(GREEN)
    for row in range(ROWS):
        for col in range(COLS):
            if (row + col) % 2 == 0:
                pygame.draw.rect(
                    surf,
                    DARK_GREEN,
                    pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE),
                )


def draw_obstacles(surf):
    for col, row in OBSTACLE_CELLS:
        rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        rect = rect.inflate(-4, -4)
        pygame.draw.rect(surf, ROCK, rect, border_radius=8)
        pygame.draw.rect(surf, ROCK_EDGE, rect, width=3, border_radius=8)


# ----- game state -----
class Game:
    MENU, PLAYING, PAUSED, GAME_OVER = "menu", "playing", "paused", "game_over"

    def __init__(self, screen, assets):
        self.screen = screen
        self.assets = assets

        self.highscores = load_highscores()
        self.state = Game.MENU
        self.selected = 0  # highlighted entry in the menu
        self.mode = MODES[0]  # mode of the current / last game
        self.snake = None
        self.fruit = None
        self.score = 0
        self.apples = 0
        self.interval = START_INTERVAL
        self.new_record = False

    @property
    def blocked(self):
        return OBSTACLE_CELLS if self.mode.obstacles else frozenset()

    # -- state transitions --
    def start(self, mode_index=None):
        if mode_index is not None:
            self.selected = mode_index
        self.mode = MODES[self.selected]
        self.snake = Snake(wrap=self.mode.wrap)
        self.fruit = random_fruit(self.snake.body, self.blocked)
        self.score = 0
        self.apples = 0
        self.interval = START_INTERVAL
        self.new_record = False
        self.state = Game.PLAYING
        pygame.time.set_timer(MOVE, self.interval)
        self.assets.start_music()

    def pause(self):
        self.state = Game.PAUSED
        pygame.time.set_timer(MOVE, 0)
        self.assets.pause_music()

    def resume(self):
        self.state = Game.PLAYING
        pygame.time.set_timer(MOVE, self.interval)
        self.assets.unpause_music()

    def end(self):
        self.state = Game.GAME_OVER
        pygame.time.set_timer(MOVE, 0)
        self.assets.stop_music()
        self.assets.play_game_over()

        scores = self.highscores[self.mode.id]
        self.new_record = self.score > 0 and self.score > scores[0]
        self.highscores[self.mode.id] = sorted(scores + [self.score], reverse=True)[:3]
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
            self.assets.play_crunch()
            self.fruit = random_fruit(snake.body, self.blocked)
            self.speed_up()

        if self.fruit is None:  # board is full: the player has won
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
        screen = self.screen
        screen.fill(LIGHT_BLUE)
        draw_text(screen, "Serpent", 64, WIDTH / 2, HEIGHT / 5)
        for i, mode in enumerate(MODES):
            y = 195 + 48 * i
            if i == self.selected:
                draw_text(screen, f"> {i + 1}. {mode.name} <", 30, WIDTH / 2, y, YELLOW)
            else:
                draw_text(screen, f"{i + 1}. {mode.name}", 30, WIDTH / 2, y)
        draw_text(screen, MODES[self.selected].desc, 18, WIDTH / 2, 365)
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
        screen = self.screen
        screen.fill(LIGHT_BLUE)
        draw_text(
            screen, f"Your score is: {self.score}", 48, WIDTH / 2, HEIGHT / 6 + 20
        )
        if self.new_record:
            draw_text(screen, "New high score!", 28, WIDTH / 2, HEIGHT / 6 + 60)
        draw_text(
            screen,
            f"Highscores - {self.mode.name}",
            34,
            WIDTH / 2,
            2 * HEIGHT / 5 + 20,
        )
        for i, value in enumerate(self.highscores[self.mode.id]):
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
        screen = self.screen
        draw_grass(screen)
        if self.mode.obstacles:
            draw_obstacles(screen)
        self.snake.draw(screen, self.assets.images)
        if self.fruit is not None:
            screen.blit(
                self.assets.images["apple"],
                pygame.Rect(
                    self.fruit.x * CELL_SIZE,
                    self.fruit.y * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE,
                ),
            )
        best = max(self.highscores[self.mode.id][0], self.score)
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
    pygame.init()
    try:
        pygame.mixer.init()
        audio = True
    except pygame.error:
        audio = False

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Serpent")
    clock = pygame.time.Clock()

    assets = Assets(audio)
    game = Game(screen, assets)

    running = True
    while running:
        for event in pygame.event.get():
            if not game.handle_event(event):
                running = False
        game.draw()
        clock.tick(FPS)

    assets.stop_music()
    pygame.quit()
