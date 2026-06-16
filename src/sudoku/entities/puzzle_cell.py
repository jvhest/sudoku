# from enum import Enum


# class Mode(Enum):
#     NONE, INSERT, MARK = range(3)

PLAY = 1
SOLVED = 2


class Cell:
    def __init__(self, row: int, col: int) -> None:
        # self.value: list[int] = [value, value, value]
        self.value = 0
        self.start_val = 0
        self.solved_val = 0
        self.marks: list[int] = []
        self.row = row
        self.col = col
        # self.mode: Mode
        # there is a conflict in the grid
        self.warning: bool = False
        # the played value is not equal to solved_val
        self.error: bool = False

    def set_warning(self, value: bool) -> None:
        self.warning = value

    def set_error(self, value: bool) -> None:
        self.error = value

    def init_marks(self, marks: list[int]) -> None:
        # used when loading a saved puzzle
        self.marks = marks

    def clear_marks(self) -> None:
        # used when loading a saved puzzle
        self.marks = []

    def add_mark(self, number: int) -> None:
        # if 0 wipe the marks else add to marks list
        if number == 0:
            self.marks = []
        elif len(self.marks) < 4:
            self.marks += [number]

    def set_value(self, number: int):
        # if 0 wipe value else set the value
        if number == 0:
            self.warning = False
            self.error = False
        self.value = number

    def get_value(self, source: int = PLAY):
        return self.value if source == PLAY else self.solved_val

    def set_to_start(self) -> None:
        # reset cell to start position
        self.value = self.start_val
        self.marks = []
        self.error = False
        self.warning = False

    def set_to_solved(self) -> None:
        # used for hints
        self.value = self.solved_val

    def validate(self) -> None:
        if self.value != 0:
            self.error = self.value != self.solved_val

    def is_mutable(self) -> bool:
        # the start_val of mutable cells is 0
        return self.start_val == 0
