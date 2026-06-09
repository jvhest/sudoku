import json

from ..entities.puzzle_grid import Grid


def _start_to_string(grid: Grid) -> str:
    grid_str = ""
    for r in range(1, 10):
        for c in range(1, 10):
            grid_str += str(grid[r, c].start_val)
        grid_str += "/"
    return grid_str[:-1]


def _play_to_string(grid: Grid) -> str:
    grid_str = ""
    for r in range(1, 10):
        for c in range(1, 10):
            grid_str += str(grid[r, c].play_val)
        grid_str += "/"
    return grid_str[:-1]


def _solved_to_string(grid: Grid) -> str:
    grid_str = ""
    for r in range(1, 10):
        for c in range(1, 10):
            grid_str += str(grid[r, c].solved_val)
        grid_str += "/"
    return grid_str[:-1]


def _marks_to_string(grid: Grid) -> str:
    marks_str = ""
    for r in range(1, 10):
        for c in range(1, 10):
            for m in grid[r, c].marks:
                marks_str += str(m)
            marks_str += "|"
        marks_str = marks_str[:-1] + "/"
    return marks_str[:-1]


def save_puzzle_game(game_data: dict, game_path: str, level: str, grid: Grid) -> None:
    "Write current state of puzzle to file."
    data = game_data[level]["puzzle"]

    data["original"] = _start_to_string(grid)
    data["current"] = _play_to_string(grid)
    data["solution"] = _solved_to_string(grid)
    data["marks"] = _marks_to_string(grid)

    with open(game_path, "w") as f:
        f.write(json.dumps(game_data, indent=1))
