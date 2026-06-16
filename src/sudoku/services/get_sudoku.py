from __future__ import annotations
from datetime import datetime
import json
import os
from typing import Annotated, Any

import typer

import requests
from bs4 import BeautifulSoup


CFG_DIR = "/home/jvh/.local/share/sudoku"


URL_NYTIMES = "https://www.nytimes.com/puzzles/sudoku/medium"
URL_WEBSUDOKU = "https://east.websudoku.com/?level="


def get_puzzle_page(url: str) -> bytes | None:
    response = requests.get(url)
    return response.content if response.ok else None


def prepare_puzzle_string(puzzle: str) -> str:
    """Split puzzle_list in row of 9 chars by
    inserting '/' char after every 9 chars."""
    puzzle_str = ""
    for i in range(9):
        for j in range(9):
            puzzle_str += puzzle[(i * 9) + j]
        puzzle_str += "/"
    return puzzle_str[:-1]


def scrape_websudoku(level: str) -> dict[str, str] | None:
    level_id = {"none": "", "easy": "1", "medium": "2", "hard": "3", "evil": "4"}[level]
    puzzle_page = get_puzzle_page(URL_WEBSUDOKU + level_id)

    if puzzle_page:
        # puzzle_id = BeautifulSoup(puzzle_page, "html.parser").find("input", attrs={"name": "id"})["value"]
        solution = BeautifulSoup(puzzle_page, "html.parser").find("input", attrs={"name": "cheat"})["value"]
        editmask = BeautifulSoup(puzzle_page, "html.parser").find("input", attrs={"id": "editmask"})["value"]

        # 0 in editmask represent the start-values of the puzzle
        puzzle_string = ""
        for n in range(len(solution)):
            puzzle_string += "0" if editmask[n] == "1" else solution[n]

        original: dict[str, str] = {}
        original[level] = prepare_puzzle_string(puzzle_string)

        return original

    else:
        print("website 'websudoku.com' niet bereikbaar")


def scrape_nytimes() -> dict[str, str] | None:
    puzzle_page = get_puzzle_page(URL_NYTIMES)

    if puzzle_page:
        s = BeautifulSoup(puzzle_page, "html.parser").find("div", attrs={"class": "pz-game-screen"}).find("script").text
        dict_as_text = s[s.index("{") :]
        puzzle_data = eval(dict_as_text)

        original: dict[str, str] = {}
        original["easy"] = prepare_puzzle_string(
            "".join([str(x) for x in puzzle_data["easy"]["puzzle_data"]["puzzle"]])
        )
        original["medium"] = prepare_puzzle_string(
            "".join([str(x) for x in puzzle_data["medium"]["puzzle_data"]["puzzle"]])
        )
        original["hard"] = prepare_puzzle_string(
            "".join([str(x) for x in puzzle_data["hard"]["puzzle_data"]["puzzle"]])
        )

        return original
    else:
        print("website 'www.nytimes.com' niet bereikbaar")


def write_puzzle_json(puzzle: dict[str, Any], level: str) -> None:
    filename = puzzle["source"] + "-" + puzzle["date"] + "-" + level + ".json"
    file_path = os.path.join(CFG_DIR, filename)
    with open(file_path, "w") as f:
        f.write(json.dumps(puzzle, indent=2))


def save_puzzle(source: str, original: dict[str, str]) -> str | None:
    for level, puzzle_string in original.items():
        puzzle = {}
        puzzle["source"] = source
        puzzle["date"] = datetime.now().strftime("%Y%m%d")
        puzzle[level] = {}
        puzzle[level]["puzzle"] = {}
        puzzle[level]["puzzle"]["original"] = puzzle_string

        write_puzzle_json(puzzle, level)


def download_puzzle(source: str, level: str = "") -> None:
    "Download sudoku puzzles from internet"
    if source == "nytimes":
        puzzles = scrape_nytimes()
        if puzzles:
            save_puzzle(source, puzzles)

    elif source == "websudoku":
        if level != "":
            puzzles = scrape_websudoku(level)
            if puzzles:
                save_puzzle(source, puzzles)
        else:
            print("level argument required!")

    else:
        print(f"Source: {source} unknown")
