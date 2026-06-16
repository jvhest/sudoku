from enum import Enum

from .puzzle_cell import Cell


# class DataSource(Enum):
#     PLAY, SOLVED = range(2)

PLAY = 1
SOLVED = 2


NONE = 0
INSERT = 1
MARK = 2

# class Mode(Enum):
#     NONE, INSERT, MARK = range(3)


def incr_index(idx: int) -> int:
    return idx + 1 if idx < 9 else idx


def decr_index(idx: int) -> int:
    return idx - 1 if idx > 1 else idx


class Grid:
    """Represents the data of all the Cell's in the Puzzle
    The rows and columns all have Cell objects.
    The index for rows and columns has a range of 1..9."""

    def __init__(self) -> None:
        self.grid: list[list[Cell]] = []
        self.init_grid()
        self.mode: int = NONE
        self.source: int = PLAY
        self.curr_row: int
        self.curr_col: int
        self.curr_cell: Cell
        self.set_current_cell(5, 5)

    def set_current_cell(self, row: int, col: int) -> None:
        self.curr_row: int = row
        self.curr_col: int = col
        self.curr_cell: Cell = self.grid[row][col]

    def init_grid(self) -> None:
        """
        Fill a 10 x 10 grid with Cell objects.

        First row and first column are dummies filled with value -1
        This way the `regular` playing board has indexes from 1..9
        like a real Sudoku!
        """
        for row in range(10):
            if row == 0:
                self.grid.append([Cell(0, col) for col in range(10)])
            else:
                self.grid.append([Cell(row, 0)] + [Cell(row, col) for col in range(1, 10)])

    def __getitem__(self, key: tuple[int, int]) -> Cell:
        # get access to a cell with grid[row, col] (from outside the class)
        row, col = key
        if not (0 < row < 10) and (0 < col < 10):
            raise Exception("Cell index out of bound")
        return self.grid[row][col]

    def reset_to_start(self) -> None:
        # reset all cells to start position
        for row in range(1, 10):
            for col in range(1, 10):
                self.grid[row][col].set_to_start()

    def validate(self) -> int:
        # validate all cell values for conflicts with solved_val
        error_count: int = 0
        for row in range(1, 10):
            for col in range(1, 10):
                cell = self.grid[row][col]
                cell.validate()
                if cell.value != 0 and cell.error:
                    error_count += 1
        return error_count

    def find_options(self, row: int, col: int) -> list[int]:
        # find all the valid numbers for the cell[row, col]
        used = {self.grid[row][c].value for c in range(1, 10)}
        used = used | {self.grid[r][col].value for r in range(1, 10)}
        r0 = ((row - 1) // 3) * 3 + 1  # first row of square
        c0 = ((col - 1) // 3) * 3 + 1  # first column of square
        used = used | {self.grid[r][c].value for r in range(r0, r0 + 3) for c in range(c0, c0 + 3)}.difference(
            {0},
        )
        return list(set(range(1, 10)).difference(used))

    # manipulate the current cell

    def check_valid_move(self, cell: Cell, num: int) -> None:
        # check grid for 'sudoku' conflicts and set cell.warning
        cell.set_error(False)
        cell.set_warning(num not in self.find_options(cell.row, cell.col))

        # return num in self.find_options(cell.row, cell.col)

    def input_value(self, number: int) -> None:
        if self.mode == INSERT:
            if number == 0:
                self.curr_cell.set_value(number)
            else:
                # first check valid move
                self.check_valid_move(self.curr_cell, number)
                self.curr_cell.set_value(number)
        elif self.mode == MARK:
            self.curr_cell.add_mark(number)

    def move_step(self, direction: str) -> tuple[int, int] | None:
        # stepwise movement in grid
        prev_location = (self.curr_row, self.curr_col)
        if direction == "left" and self.curr_cell.col > 1:
            self.set_current_cell(self.curr_row, decr_index(self.curr_col))
        elif direction == "right" and self.curr_col < 9:
            self.set_current_cell(self.curr_row, incr_index(self.curr_col))
        elif direction == "up" and self.curr_cell.row > 1:
            self.set_current_cell(decr_index(self.curr_row), self.curr_col)
        elif direction == "down" and self.curr_cell.row < 9:
            self.set_current_cell(incr_index(self.curr_row), self.curr_col)
        else:
            prev_location = None  # there was no move
        return prev_location

    def move_to(self, row: int, col: int) -> tuple[int, int]:
        # move from curr_cell to new location
        prev_location = (self.curr_row, self.curr_col)
        self.set_current_cell(row, col)
        return prev_location
