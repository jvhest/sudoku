from enum import Enum

import pygame


class Mode(Enum):
    NONE, INSERT, MARK = range(3)


class Cell:
    def __init__(self, row: int, col: int) -> None:
        # self.value: list[int] = [value, value, value]
        self.start_val = 0
        self.play_val = 0
        self.solved_val = 0
        self.marks: list[int] = []
        self.row = row
        self.col = col
        self.location: tuple[int, int]  # x,y location on screen for this Cell
        self.surface: pygame.Surface  # display  surface for this cell
        self.mode: Mode
        self.invalid: bool = False
        self.error: bool = False

    def init_marks(self, marks: list[int]) -> None:
        self.marks = marks

    def add_mark(self, num: int) -> None:
        if len(self.marks) < 4:
            self.marks += [num]

    def clear_marks(self) -> None:
        self.marks = []

    def set_mode(self, mode: Mode) -> None:
        self.mode = mode

    def set_invalid(self, status: bool) -> None:
        self.invalid = status

    def set_error(self, status: bool) -> None:
        self.error = status

    def clear_number(self) -> None:
        self.play_val = 0
        self.set_invalid(False)
        self.set_error(False)

    def reset(self) -> None:
        self.play_val = self.start_val
        self.clear_marks()
        self.error = False
        self.mode = Mode.NONE
        self.invalid = False

    def set_solved(self) -> None:
        self.play_val = self.solved_val

    def validate(self) -> None:
        self.error = False
        if self.play_val != 0:
            self.error = self.play_val != self.solved_val

    # def is_valid_number(self, val: int) -> bool:
    #     return val == self.solved_val

    def is_mutable(self) -> bool:
        "The cells filled at start of game are NOT mutable"
        return self.start_val == 0

    def is_error(self):
        return self.error

    def is_active_mode(self):
        return bool(self.mode)
