# Serpent

A snake game in Python and pygame with three game modes, sprite graphics, sound, increasing speed, pause and per-mode highscores.

<p align="center">
    <img src="docs/gifs/gameplay.gif" alt="Serpent gameplay" width="600">
</p>

## Game modes

Pick a mode from the start menu. Each mode keeps its own top 3 highscores.

<table>
    <tr>
        <th align="center">Classic</th>
        <th align="center">Torus (wrap-around)</th>
        <th align="center">Obstacles</th>
    </tr>
    <tr>
        <td align="center"><img src="docs/gifs/classic.gif" alt="Classic mode" width="260"></td>
        <td align="center"><img src="docs/gifs/torus.gif" alt="Torus mode" width="260"></td>
        <td align="center"><img src="docs/gifs/obstacles.gif" alt="Obstacles mode" width="260"></td>
    </tr>
    <tr>
        <td align="center">Hitting a wall or yourself ends the game.</td>
        <td align="center">The edges wrap to the opposite side; only your own body can stop you.</td>
        <td align="center">Rocks in the middle of the map and the walls are deadly.</td>
    </tr>
</table>

## Features

- Three game modes, chosen from the start menu
- The snake speeds up as you eat apples
- Pause and resume at any time
- Separate top-3 highscores for every mode
- Buffered turns, so quick key presses never make the snake reverse into itself

## Controls

| Key | Action |
| --- | --- |
| Arrow keys | Move the snake |
| Up / Down, Enter (or 1-3) | Choose and start a mode in the menu |
| P or Space | Pause / resume |
| R / M | Play again / back to the menu (game-over screen) |
| Esc | Quit |

## Installation

Requires Python 3.9 or newer.

```bash
git clone https://github.com/KrystianPog/serpent
cd serpent
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Alternatively, run it as a module from inside the `src` folder: `python -m serpent`.

## Project structure

```
serpent/
    main.py                # entry point: python main.py
    requirements.txt
    assets/
        images/            # snake and apple sprites
        sounds/            # music and sound effects
    docs/gifs/              # gameplay GIFs used in this README
    src/serpent/
        __main__.py        # python -m serpent
        settings.py        # constants, game modes, obstacle layout, paths
        assets.py          # loading images and sounds
        snake.py           # Snake class, grid helpers, fruit spawning
        highscores.py      # reading and writing highscores.json
        game.py            # game state machine, drawing, main loop
```

## Highscores

Scores are stored in `highscores.json` in the project folder. The file is created automatically after your first game and is ignored by git:

```json
[{"classic": [0, 0, 0], "torus": [0, 0, 0], "obstacles": [0, 0, 0]}]
```