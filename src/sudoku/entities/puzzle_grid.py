from .puzzle_cell import Cell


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
        self.curr_cell: Cell = self.grid[5][5]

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

    def reset_to_start(self) -> None:
        "Overwite `play` data_map with start values"
        for row in range(1, 10):
            for col in range(1, 10):
                self.grid[row][col].reset()

    def validate(self) -> None:
        for row in range(1, 10):
            for col in range(1, 10):
                self.grid[row][col].validate()

    # stepping curr_cell throu the grid
    def move_right(self) -> None:
        if self.curr_cell.col < 9:
            self.curr_cell = self.grid[self.curr_cell.row][incr_index(self.curr_cell.col)]

    def move_left(self) -> None:
        if self.curr_cell.col > 1:
            self.curr_cell = self.grid[self.curr_cell.row][decr_index(self.curr_cell.col)]

    def move_down(self) -> None:
        if self.curr_cell.row < 9:
            self.curr_cell = self.grid[incr_index(self.curr_cell.row)][self.curr_cell.col]

    def move_up(self) -> None:
        if self.curr_cell.row > 1:
            self.curr_cell = self.grid[decr_index(self.curr_cell.row)][self.curr_cell.col]

    def find_options(self, row: int, col: int) -> list[int]:
        "Find all the valid numbers for the cell[row, col]."
        used = {self.grid[row][c].play_val for c in range(1, 10)}
        used = used | {self.grid[r][col].play_val for r in range(1, 10)}
        r0 = ((row - 1) // 3) * 3 + 1  # first row of square
        c0 = ((col - 1) // 3) * 3 + 1  # first column of square
        used = used | {self.grid[r][c].play_val for r in range(r0, r0 + 3) for c in range(c0, c0 + 3)}.difference(
            {0},
        )
        return list(set(range(1, 10)).difference(used))

    def get_cell(self, row: int, col: int) -> Cell:
        return self.grid[row][col]

    def is_valid_move(self, cell: Cell, num: int) -> bool:
        """Check column, row and sub-grid for num."""
        row, col = cell.row, cell.col
        # is num in range of 1..9
        if not 0 < num < 10:
            return False
        return num in self.find_options(row, col)

    def __getitem__(self, key: tuple[int, int]) -> Cell:
        "Get access to a Cell with self.grid[row, col]"
        row, col = key
        if not (0 < row < 10) and (0 < col < 10):
            raise Exception("Cell index out of bound")
        return self.grid[row][col]
