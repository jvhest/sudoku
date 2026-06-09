import json
import sys

import pygame

from ..entities.puzzle_cell import Mode
from ..entities.puzzle_grid import Grid
from .display_board import BoardDisplay
from .load_puzzle import setup_game
from .save_puzzle import save_puzzle_game

VALID_DIGIT_EVENTS = [
    pygame.K_1,
    pygame.K_2,
    pygame.K_3,
    pygame.K_4,
    pygame.K_5,
    pygame.K_6,
    pygame.K_7,
    pygame.K_8,
    pygame.K_9,
]
VALID_NAV_EVENTS = [
    pygame.K_h,
    pygame.K_j,
    pygame.K_k,
    pygame.K_l,
    pygame.K_LEFT,
    pygame.K_DOWN,
    pygame.K_UP,
    pygame.K_RIGHT,
]


# def keyboard_navigate(
#     grid: GridData,
#     key: int,  # event: pygame.event,
# ) -> CellData:
#     """Navigate focused cell in 'insert-mode'.
#     Using keys h, j, k, l or left, down, up, right"""
#     curr_cell = grid.curr_cell
#     mode_org = curr_cell.mode
#     curr_cell.set_mode(Mode.NONE)
#     board.display_cell(curr_cell)
#
#     if key in [pygame.K_h, pygame.K_LEFT]:
#         grid.move_left()
#     if key in [pygame.K_j, pygame.K_DOWN]:
#         grid.move_down()
#     if key in [pygame.K_k, pygame.K_UP]:
#         grid.move_up()
#     if key in [pygame.K_l, pygame.K_RIGHT]:
#         grid.move_right()
#
#     curr_cell = grid.curr_cell
#     curr_cell.set_mode(mode_org)
#     board.display_cell(curr_cell)
#     pygame.display.update()
#     return curr_cell


class GameLoop:
    def __init__(self, game_path: str, level: str) -> None:
        self.level = level  # easy, medium or hard
        self.game_path = game_path

        with open(game_path) as f:
            self.game_data = json.loads(f.read())

        self.grid: Grid = Grid()
        setup_game(self.game_data, self.level, self.grid)
        self.board = BoardDisplay(self.grid)

    def run_main_loop(self) -> None:
        self.curr_mode = Mode.INSERT
        self.insert_mode()
        print("Normal-mode")
        run: bool = True
        while run:
            # play game
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    # command mode
                    if event.unicode == ":":
                        self.command_mode()
                        print("Normal-mode")

                    # insert-mode
                    if event.key == pygame.K_i:
                        self.insert_mode()
                        print("Normal-mode")
                        # break

                #     # quit game
                #     if event.mod & pygame.KMOD_CTRL and event.key == pygame.K_q:
                #         run = False
                #         pygame.quit()
                #         return
                #
                # # close button window
                # if event.type == pygame.QUIT:
                #     run = False
                #     pygame.quit()
                #     return

    def command_mode(self) -> None:
        """Handle commands in 'command-mode'."""
        print("Command-mode")
        run: bool = True
        while run:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:  # quit game
                        pygame.quit()
                        sys.exit()

                    # Toggle between current Play and Solution
                    if event.key == pygame.K_s:
                        self.board.toggle_source()
                        self.board.display_puzzle()
                        run = False
                        break

                    # Reset puzzle to start
                    if event.key == pygame.K_r:
                        self.board.reset_puzzle()
                        run = False
                        break

                    # write sudoku data
                    if event.key == pygame.K_w:
                        save_puzzle_game(self.game_data, self.game_path, self.level, self.grid)
                        run = False
                        break

                    # verify current-move
                    if event.key == pygame.K_v:
                        self.board.validate_puzzle()
                        run = False
                        break

    def insert_mode(self) -> None:
        """We only update cells in `current` state"""
        curr_cell = self.grid.curr_cell
        curr_cell.set_mode(self.curr_mode)
        self.board.display_cell(curr_cell)

        print("Insert-mode")
        run: bool = True
        while run:
            for event in pygame.event.get():
                pygame.display.update()
                if event.type == pygame.KEYDOWN:
                    # leave insert-mode
                    if event.key == pygame.K_ESCAPE:
                        curr_cell.set_mode(Mode.NONE)
                        self.board.display_cell(curr_cell)
                        run = False
                        break

                    # toggle between insert and mark mode
                    if event.key == pygame.K_m:
                        self.curr_mode = Mode.INSERT if self.curr_mode == Mode.MARK else Mode.MARK
                        curr_cell.set_mode(self.curr_mode)
                        self.board.display_cell(curr_cell)
                        continue

                    # check for navigation keys
                    if event.key in VALID_NAV_EVENTS:
                        mode_org = curr_cell.mode
                        curr_cell.set_mode(Mode.NONE)
                        self.board.display_cell(curr_cell)

                        if event.key in [pygame.K_h, pygame.K_LEFT]:
                            self.grid.move_left()
                        if event.key in [pygame.K_j, pygame.K_DOWN]:
                            self.grid.move_down()
                        if event.key in [pygame.K_k, pygame.K_UP]:
                            self.grid.move_up()
                        if event.key in [pygame.K_l, pygame.K_RIGHT]:
                            self.grid.move_right()

                        curr_cell = self.grid.curr_cell
                        curr_cell.set_mode(mode_org)
                        self.board.display_cell(curr_cell)
                        pygame.display.update()
                        continue

                    # update current cell with valid "solved" value
                    if event.unicode == "?" and self.curr_mode == Mode.INSERT:
                        if curr_cell.is_mutable():
                            curr_cell.set_solved()
                            self.board.display_cell(curr_cell)
                        continue

                    # clear current cell
                    if event.key == pygame.K_0:
                        if curr_cell.is_mutable():
                            if self.curr_mode == Mode.INSERT:
                                curr_cell.play_val = 0
                                curr_cell.set_invalid(False)
                                curr_cell.set_error(False)
                            else:
                                curr_cell.clear_marks()
                            self.board.display_cell(curr_cell)
                        continue

                    # valid input
                    if event.key in VALID_DIGIT_EVENTS:
                        if curr_cell.is_mutable():
                            num = event.key - 48
                            if self.curr_mode == Mode.INSERT:
                                if self.grid.is_valid_move(curr_cell, num):
                                    curr_cell.set_invalid(False)
                                else:
                                    curr_cell.set_invalid(True)
                                curr_cell.play_val = num
                            else:
                                curr_cell.add_mark(num)
                            self.board.display_cell(curr_cell)
                        continue
            pygame.display.update()
