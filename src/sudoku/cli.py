"""
example of puzzle (nyt) stored in json file:
{
 "date": "20250518",
 "easy": {
  "puzzle_id": 150134,
  "puzzle": {
   "original": "280913070/507600030/360200809/709000280/006401000/000028064/613000500/050067010/070050320",
   "current": "284913675/597684132/361275849/749536281/826491753/135728964/613842597/952367418/478159326",
   "solution": "284913675/597684132/361275849/749536281/826491753/135728964/613842597/952367418/478159326",
   "marks": "||||||||/||||||||/||||||||/||||||||/||||||||/||||||||/||||||||/||||||||/||||||||"
  }
 },
"""

import os
import sys
from typing import Annotated

import typer

from .services.game_loop import GameLoop
from .services.get_sudoku import download_puzzle

CFG_DIR = "/home/jvh/.local/share/sudoku"


def load_config_last_used() -> tuple[str, str]:
    "Load the config for the most recently used sudoku puzzle"
    file_path = os.path.join(CFG_DIR, "current-sudoku-puzzle.cfg")
    with open(file_path) as f:
        lines = f.readlines()
        if len(lines) == 2:
            puzzle_path = lines[0].strip()
            level = lines[1].strip()
        else:
            print("current-sudoku-puzzle.cfg not found or corrupted")
            sys.exit()
    return puzzle_path, level


def load_config_new(source: str, date: str, level: str) -> str:
    "Load the config for a new sudoku puzzle (in archive)"
    puzzle_path = os.path.join(CFG_DIR, f"{source}-{date}-{level}.json")

    # save this sudoku puzzle as the current puzzle (for next re-open)
    file_path = os.path.join(CFG_DIR, "current-sudoku-puzzle.cfg")
    with open(file_path, "w") as f:
        f.write(puzzle_path + "\n")
        f.write(level)
    return puzzle_path


app = typer.Typer()


SOURCE_TYPE = Annotated[str, typer.Argument(help="Name of sudoku source: `nytimes` | `websudoku`")]
DATE_TYPE = Annotated[str, typer.Argument(help="Date of sudoku puzzle as used in filename: `yyyymmdd`")]
LEVEL_TYPE = Annotated[str, typer.Argument(help="Level of difficulty: `easy, medium, hard, evil`")]


@app.command("open")
def open_last_used_puzzle() -> None:
    "Reopen the last used (and stored) sudoku puzzle"
    puzzle_path, level = load_config_last_used()

    puzzle = GameLoop(puzzle_path, level)
    puzzle.run_main_loop()


@app.command("open-new")
def open_other_puzzle(
    source: SOURCE_TYPE,
    date: DATE_TYPE,
    level: LEVEL_TYPE,
) -> None:
    "Open one of the sudoku puzzles stored on disk"
    puzzle_path = load_config_new(source, date, level)

    puzzle = GameLoop(puzzle_path, level)
    puzzle.run_main_loop()


@app.command("get")
def get_new_puzzle(source: SOURCE_TYPE, level: LEVEL_TYPE = "") -> None:
    # Download new sudoku and store in archive:websudoku:websudoku
    download_puzzle(source, level)


if __name__ == "__main__":
    app()
