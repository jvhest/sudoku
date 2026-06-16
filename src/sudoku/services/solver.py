"""
https://www.youtube.com/watch?v=I2lOwRiGNy4
https://github.com/PiyushG14/Pygame-sudoku/blob/main/sudoku_solver.py
https://github.com/PiyushG14/Pygame-sudoku/blob/main/sudoku.py
"""

from ..entities.puzzle_grid import Grid


class Solver:
    "Solves the sudoku-grid based on the `fixed`' values of the puzzle"

    def __init__(self, grid_data: Grid) -> None:
        self.grid_data = grid_data

    def solve_sudoku(self) -> bool:
        """doc"""
        # step 1: pre-fill solution with hidden singles
        for row in range(1, 10):
            for col in range(1, 10):
                if self.grid_data[row, col].is_mutable():
                    options = self.grid_data.find_options(row, col)
                    if len(options) == 1:
                        self.grid_data[row, col].value = options[0]

        # step 2: use backtracking to fill remaining empty cells
        if self.solver():
            print("Puzzle is solved !!!!")
            return True
        else:
            print("Puzzle could not be solved !!!!")
            return False

    def solver(self) -> int | None:
        for row in range(1, 10):
            for col in range(1, 10):
                if self.grid_data[row, col].value == 0:
                    options = self.grid_data.find_options(row, col)
                    for num in options:
                        self.grid_data[row, col].value = num
                        if self.solver():
                            return True
                        self.grid_data[row, col].value = 0
                    return False
        return True
