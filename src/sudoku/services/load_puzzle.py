# example of NYT sudoku format:
# under "puzzle" there is always an "original"
# "current", "solution" and "marks" is only available is the puzzle has been used (and saved)
# {
#     "date": "20260415",
#     "easy": {
#         "puzzle_id": 151129,
#         "puzzle": {
#             "original": "008100293/943820000/020903480/800010065/290004700/300005900/002561000/580000001/017300042"
#         },
#     },
#     "medium": {
#         "puzzle_id": 151130,
#         "puzzle": {
#             "original": "390100000/000080600/604000000/000900008/200600130/000308500/000020005/407001000/000495080",
#             "current": "390164070/000089640/604000050/000942068/200650130/000308520/000720015/457831290/000495080",
#             "solution": "395164872/721589643/684273951/513942768/248657139/976318524/839726415/457831296/162495387",
#             "marks": "||||||||/|||25|||||/|||25|37|37|||/||||||||/||||||||/||||||||/|||||36|||/||||36||||/||||||||",
#         },
#     },
#     "hard": {
#         "puzzle_id": 151131,
#         "puzzle": {
#             "original": "030000480/017008000/006720001/020030000/080006200/100040900/070000600/600900014/000000000"
#         },
#     },
# }

import sys

from ..entities.puzzle_grid import Grid
from .solver import Solver

START: int = 0
PLAY: int = 1
SOLVED: int = 2


# example data str:
# "280913070/507600030/360200809/709000280/006401000/000028064/613000500/050067010/070050320"
def _load_grid_start(data: str, grid: Grid) -> None:
    for row, data_row in enumerate(data.split("/")):
        for col, val in enumerate([int(s) for s in list(data_row)]):
            grid[row + 1, col + 1].start_val = val


def _load_grid_play(data: str, grid: Grid) -> None:
    for row, data_row in enumerate(data.split("/")):
        for col, val in enumerate([int(s) for s in list(data_row)]):
            grid[row + 1, col + 1].value = val


def _load_grid_solved(data: str, grid: Grid) -> None:
    for row, data_row in enumerate(data.split("/")):
        for col, val in enumerate([int(s) for s in list(data_row)]):
            grid[row + 1, col + 1].solved_val = val


# example marks str:
# "||||||||/||||||||/|||24|||||/||||||||/|||187|||||/||||||||/||||||||/||||||||/||||||||"
def _load_grid_marks(marks: str, grid: Grid) -> None:
    for row, marks_row in enumerate(marks.split("/")):
        for col, mark in enumerate(marks_row.split("|")):
            grid[row + 1, col + 1].marks = [int(s) for s in list(mark)]


def setup_game(game_data: dict, level: str, grid: Grid) -> None:
    "Load sudoku data and setup new game or resume an old game."
    data = game_data[level]["puzzle"]
    print(data)
    # initialise grid with starting puzzle
    _load_grid_start(data["original"], grid)
    _load_grid_play(data["original"], grid)

    if "solution" not in data:
        # this is a new game and needs to be solved
        # use pla data to solve and swap later to solved.
        if not Solver(grid).solve_sudoku():
            sys.exit()
        # copy play data to solved data
        for row in range(1, 10):
            for col in range(1, 10):
                grid[row, col].solved_val = grid[row, col].value
                grid[row, col].value = grid[row, col].start_val
    else:
        # load saved solution & current game & markings
        _load_grid_play(data["current"], grid)
        _load_grid_solved(data["solution"], grid)
        _load_grid_marks(data["marks"], grid)
