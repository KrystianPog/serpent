"""The snake itself plus grid helpers (neighbour direction, fruit spawning)."""

import random

import pygame
from pygame.math import Vector2

from .settings import CELL_SIZE, COLS, ROWS

HEAD_SPRITES = {
    (1, 0): "head_left",
    (-1, 0): "head_right",
    (0, 1): "head_up",
    (0, -1): "head_down",
}

TAIL_SPRITES = {
    (1, 0): "tail_left",
    (-1, 0): "tail_right",
    (0, 1): "tail_up",
    (0, -1): "tail_down",
}


def step(a, b):
    """Unit vector pointing from cell a to the neighbouring cell b.
    Also works across the screen edge (needed in torus mode)."""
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


class Snake:
    def __init__(self, wrap=False):
        self.wrap = wrap
        self.body = [Vector2(7, 2), Vector2(6, 2), Vector2(5, 2), Vector2(4, 2)]
        self.direction = Vector2(1, 0)
        self.queue = []  # buffered turns (max 2)
        self.new_element = False

    # -- control --
    def turn(self, new_dir):
        last = self.queue[-1] if self.queue else self.direction
        if new_dir != last and new_dir != -last and len(self.queue) < 2:
            self.queue.append(new_dir)

    # -- movement --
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

    # -- collisions --
    def hit_wall(self):
        if self.wrap:
            return False
        head = self.body[0]
        return not (0 <= head.x < COLS and 0 <= head.y < ROWS)

    def hit_self(self):
        return self.body[0] in self.body[1:]

    # -- drawing --
    def _head_sprite(self):
        relation = step(self.body[0], self.body[1])
        return HEAD_SPRITES.get((int(relation.x), int(relation.y)), "head_right")

    def _tail_sprite(self):
        relation = step(self.body[-1], self.body[-2])
        return TAIL_SPRITES.get((int(relation.x), int(relation.y)), "tail_right")

    def draw(self, surface, images):
        last = len(self.body) - 1

        for index, element in enumerate(self.body):
            rect = pygame.Rect(
                int(element.x * CELL_SIZE),
                int(element.y * CELL_SIZE),
                CELL_SIZE,
                CELL_SIZE,
            )

            if index == 0:
                surface.blit(images[self._head_sprite()], rect)
            elif index == last:
                surface.blit(images[self._tail_sprite()], rect)
            else:
                prev_el = step(element, self.body[index + 1])
                next_el = step(element, self.body[index - 1])
                if prev_el.x == next_el.x:
                    surface.blit(images["body_vertical"], rect)
                elif prev_el.y == next_el.y:
                    surface.blit(images["body_horizontal"], rect)
                else:
                    if (prev_el.x == 1 and next_el.y == 1) or (
                        prev_el.y == 1 and next_el.x == 1
                    ):
                        surface.blit(images["body_ES"], rect)
                    if (prev_el.x == 1 and next_el.y == -1) or (
                        prev_el.y == -1 and next_el.x == 1
                    ):
                        surface.blit(images["body_NE"], rect)
                    if (prev_el.x == -1 and next_el.y == -1) or (
                        prev_el.y == -1 and next_el.x == -1
                    ):
                        surface.blit(images["body_WN"], rect)
                    if (prev_el.x == -1 and next_el.y == 1) or (
                        prev_el.y == 1 and next_el.x == -1
                    ):
                        surface.blit(images["body_SW"], rect)
