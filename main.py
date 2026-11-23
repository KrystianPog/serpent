"""Run the game with: python main.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from src.serpent.game import main

if __name__ == "__main__":
    main()
