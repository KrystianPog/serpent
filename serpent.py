import pygame
import random
import time
import json
from pygame.math import Vector2

from pygame.locals import (
        K_UP,
        K_DOWN,
        K_LEFT,
        K_RIGHT,
        K_ESCAPE,
        KEYDOWN,
        KEYUP,
        QUIT,
        USEREVENT
        )    

pygame.init()
pygame.mixer.init()

# ekran aplikacji
WIDTH = 720
HEIGHT = 480
cell_size = 40
screen = pygame.display.set_mode([WIDTH,HEIGHT])
pygame.display.set_caption("Serpent")

# kolory
WHITE = (255,255,255)
LIGHT_BLUE = (135,206,250)
GREEN = (175,215,70)
DARK_GREEN = (167, 209, 61)

screen.fill(LIGHT_BLUE)
pygame.display.flip()

# funkcje pomocnicze
font_name = pygame.font.match_font('arial')

def draw_text(surf, text, size, x, y):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.midbottom = (x,y)
    surf.blit(text_surface,text_rect)

def draw_score(surf, text, size, x, y):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.bottomleft = (x,y)
    surf.blit(text_surface,text_rect)

def show_go_screen():
    screen.fill(LIGHT_BLUE)
    draw_text(screen, "Serpent", 64, WIDTH/2, HEIGHT/4)
    draw_text(screen, "Arrow keys to move, Esc to quit.", 22, WIDTH/2, HEIGHT/2)
    draw_text(screen, "Press a key to begin.", 18, WIDTH/2, 3*HEIGHT/4)
    pygame.display.flip()
    waiting = True
    while waiting:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    pygame.quit()
                    quit()
            if event.type == KEYUP:
                waiting = False

def show_end_screen():
    pygame.mixer.music.stop()
    death_sound = pygame.mixer.Sound('Dźwięki/game_over.wav')
    death_sound.play()

    screen.fill(LIGHT_BLUE)
    draw_text(screen, f'Your score is: {score}', 64, WIDTH/2, HEIGHT/2)
    pygame.display.flip()
    time.sleep(2)

    json_file = open('wyniki.json', 'r')
    data = json.load(json_file)
    highscores = [data[0]['1.'], data[0]['2.'], data[0]['3.']]
    highscores.append(score)
    highscores.sort(reverse=True)
    data[0]['1.'] = highscores[0]
    data[0]['2.'] = highscores[1]
    data[0]['3.'] = highscores[2]
    json_string = json.dumps(data)
    json_file = open('wyniki.json', 'w')
    json_file.write(json_string)

    screen.fill(LIGHT_BLUE)
    draw_text(screen, 'Highscores:', 64, WIDTH/2, HEIGHT/5)
    draw_text(screen, f'1.{highscores[0]}', 64, WIDTH/2, 2*(HEIGHT/5))
    draw_text(screen, f'2.{highscores[1]}', 64, WIDTH/2, 3*(HEIGHT/5))
    draw_text(screen, f'3.{highscores[2]}', 64, WIDTH/2, 4*(HEIGHT/5))
    pygame.display.flip()
    time.sleep(2)
    pygame.quit()
    quit()


def draw_grass():
    screen.fill(GREEN)
    for row in range(HEIGHT//cell_size):
        if row % 2 == 0: 
            for col in range(WIDTH//cell_size):
                if col % 2 == 0:
                    grass_rect = pygame.Rect(col * cell_size,row * cell_size,cell_size,cell_size)
                    pygame.draw.rect(screen,DARK_GREEN,grass_rect)
        else:
            for col in range(WIDTH//cell_size):
                if col % 2 != 0:
                    grass_rect = pygame.Rect(col * cell_size,row * cell_size,cell_size,cell_size)
                    pygame.draw.rect(screen,DARK_GREEN,grass_rect)

# klasa wężą
class SNAKE:
    def __init__(self):
        self.body = [Vector2(7,2), Vector2(6,2), Vector2(5,2), Vector2(4,2)]
        self.direction = Vector2(1,0)
        self.new_element = False

        # wczytywanie grafik węża
        self.head_up = pygame.image.load('Grafiki/head_up.png').convert_alpha()
        self.head_down = pygame.image.load('Grafiki/head_down.png').convert_alpha()
        self.head_right = pygame.image.load('Grafiki/head_right.png').convert_alpha()
        self.head_left = pygame.image.load('Grafiki/head_left.png').convert_alpha()
		
        self.tail_up = pygame.image.load('Grafiki/tail_up.png').convert_alpha()
        self.tail_down = pygame.image.load('Grafiki/tail_down.png').convert_alpha()
        self.tail_right = pygame.image.load('Grafiki/tail_right.png').convert_alpha()
        self.tail_left = pygame.image.load('Grafiki/tail_left.png').convert_alpha()

        self.body_vertical = pygame.image.load('Grafiki/body_vertical.png').convert_alpha()
        self.body_horizontal = pygame.image.load('Grafiki/body_horizontal.png').convert_alpha()

        self.body_NE = pygame.image.load('Grafiki/body_NE.png').convert_alpha()
        self.body_ES = pygame.image.load('Grafiki/body_ES.png').convert_alpha()
        self.body_SW = pygame.image.load('Grafiki/body_SW.png').convert_alpha()
        self.body_WN = pygame.image.load('Grafiki/body_WN.png').convert_alpha()

    def update_head(self):
        relation = self.body[1] - self.body[0]
        if relation == Vector2(1,0):
            self.head = self.head_left
        if relation == Vector2(-1,0):
            self.head = self.head_right
        if relation == Vector2(0,1):
            self.head = self.head_up
        if relation == Vector2(0,-1):
            self.head = self.head_down

    def update_tail(self):
        relation = self.body[-2] - self.body[-1]
        if relation == Vector2(1,0):
            self.tail = self.tail_left
        if relation == Vector2(-1,0):
            self.tail = self.tail_right
        if relation == Vector2(0,1):
            self.tail = self.tail_up
        if relation == Vector2(0,-1):
            self.tail = self.tail_down

    def draw_snake(self):
        self.update_head()
        self.update_tail()

        for index, element in enumerate(self.body):
            x = int(element.x * cell_size)
            y = int(element.y * cell_size)
            element_rect = pygame.Rect(x, y, cell_size, cell_size)

            if index == 0:
                screen.blit(self.head, element_rect)
            elif index == len(self.body) - 1:
                screen.blit(self.tail, element_rect)

            else:
                previous_element = self.body[index+1] - element
                next_element = self.body[index-1] - element
                if previous_element.x == next_element.x:
                    screen.blit(self.body_vertical, element_rect)
                elif previous_element.y == next_element.y:
                    screen.blit(self.body_horizontal, element_rect)
                
                else:
                    if (previous_element.x == 1 and next_element.y == 1) or (previous_element.y == 1 and next_element.x == 1):
                        screen.blit(self.body_ES, element_rect)
                    if (previous_element.x == 1 and next_element.y == -1) or (previous_element.y == -1 and next_element.x == 1):
                        screen.blit(self.body_NE, element_rect)
                    if (previous_element.x == -1 and next_element.y == -1) or (previous_element.y == -1 and next_element.x == -1):
                        screen.blit(self.body_WN, element_rect)
                    if (previous_element.x == -1 and next_element.y == 1) or (previous_element.y == 1 and next_element.x == -1):
                        screen.blit(self.body_SW, element_rect)

    def move_snake(self):
        if self.new_element == True:
            body_copy = self.body[:]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]
            self.new_element = False
        else:
            body_copy = self.body[:-1]
            body_copy.insert(0, body_copy[0] + self.direction)
            self.body = body_copy[:]

    def add_block(self):
        self.new_element = True

# Zegar
clock = pygame.time.Clock()

# pętla zadrzeń
snake = SNAKE()
score = 0
fruit_position = Vector2(random.randrange(1, WIDTH//cell_size),
                         random.randrange(2, HEIGHT//cell_size))

running = True
game_over = True
pygame.time.set_timer(USEREVENT,150)

while running:
    # plansza początkowa i inicjalizacja gry
    if game_over:
        show_go_screen()
        pygame.mixer.music.load("Dźwięki/Snowland Loop.wav")
        pygame.mixer.music.play(loops=-1)
        game_over = False

    # monitorowanie zdarzeń
    for event in pygame.event.get():
        if event.type == QUIT:
            running = False

        if event.type == USEREVENT:
            snake.move_snake()

            # wstawianie owoca
            if fruit_position == snake.body[0]:
                fruit_position = Vector2(random.randrange(1, WIDTH//cell_size),
                                         random.randrange(1, HEIGHT//cell_size))
                snake.add_block()
                score += 10

                # "Chewing, Breadstick, Single, G.wav" by InspectorJ (www.jshaw.co.uk) of Freesound.org
                crunch_sound = pygame.mixer.Sound('Dźwięki/crunch.wav')
                crunch_sound.play()

            for block in snake.body[1:]:
                if block == fruit_position:
                    fruit_position = Vector2(random.randrange(1, WIDTH//cell_size),
                                             random.randrange(1, HEIGHT//cell_size))

            # warunki końca gry
            if snake.body[0].x < 0 or snake.body[0].x > WIDTH//cell_size:
                show_end_screen()
            if snake.body[0].y < 0 or snake.body[0].y > HEIGHT//cell_size:
                show_end_screen()
            for block in snake.body[1:]:
                if block == snake.body[0]:
                    show_end_screen()

        # monitorowanie wciniętych przycisków
        if event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                running = False
            if event.key == K_UP:
                if snake.direction.y != 1:
                    snake.direction = Vector2(0,-1)
            if event.key == K_DOWN:
                if snake.direction.y != -1:
                    snake.direction = Vector2(0,1)
            if event.key == K_LEFT:
                if snake.direction.x != 1:
                    snake.direction = Vector2(-1,0)
            if event.key == K_RIGHT:
                if snake.direction.x != -1:
                    snake.direction = Vector2(1,0)

    # rysowanie elementów
    draw_grass()
    snake.draw_snake()
    draw_score(screen, f'Score: {score}', 20, 0, 20)

    apple = pygame.image.load('Grafiki/apple.png').convert_alpha()
    fruit_rect = pygame.Rect(fruit_position.x * cell_size, fruit_position.y * cell_size, cell_size, cell_size)
    screen.blit(apple, fruit_rect)

    pygame.display.flip()
    clock.tick(60)


pygame.mixer.music.stop()
pygame.mixer.quit()

pygame.quit()