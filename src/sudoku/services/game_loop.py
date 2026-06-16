import json
import os
import sys

import pygame

from sudoku.entities.puzzle_grid import Grid
from sudoku.services.load_puzzle import setup_game

from sudoku.services.board import Board


NONE = 0
INSERT = 1
MARK = 2

VALID_DIGIT_EVENTS = [
    pygame.K_0,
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


class GameLoop:
    def __init__(self, game_path: str, level: str) -> None:
        self.level = level  # easy, medium or hard
        self.game_path = game_path

        self.grid: Grid = Grid()
        with open(game_path) as f:
            self.game_data = json.loads(f.read())
        setup_game(self.game_data, self.level, self.grid)

        self.board = Board(self.grid)
        file_name = os.path.splitext(os.path.basename(game_path))[0]
        self.board.write_message("[N]", "mode")
        self.board.write_message(f"{file_name}...", "main")

    def run_main_loop(self) -> None:
        self.grid.mode = NONE
        run: bool = True
        while run:
            # play game
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    # command mode
                    if event.unicode == ":":
                        self.command_mode()
                        self.board.write_message("[N]", "mode")

                    # insert-mode
                    if event.key == pygame.K_i:
                        self.insert_mode()
                        self.board.write_message("[N]", "mode")

    def command_mode(self) -> None:
        """Handle commands in 'command-mode'."""
        self.board.write_message("[C]", "mode")
        self.board.write_message("", "main")
        run: bool = True
        while run:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    # leave insert-mode
                    if event.key == pygame.K_ESCAPE:
                        run = False
                        break

                    if event.key == pygame.K_q:  # quit game
                        pygame.quit()
                        sys.exit()

                    # Toggle between current Play and Solution
                    if event.key == pygame.K_s:
                        self.board.handle_toggle_source()
                        run = False
                        break

                    # Reset puzzle to start
                    if event.key == pygame.K_r:
                        self.board.handle_reset_puzzle()
                        run = False
                        break

                    # write sudoku data
                    if event.key == pygame.K_w:
                        self.board.handle_save_puzzle(self.game_data, self.game_path, self.level)
                        run = False
                        break

                    # verify current-move
                    if event.key == pygame.K_v:
                        self.board.handle_validate_puzzle()
                        run = False
                        break
        self.board.write_message("[N]", "mode")

    def insert_mode(self) -> None:
        """Enter insert-mode"""
        self.board.handle_enter_insert_mode()
        run: bool = True
        while run:
            for event in pygame.event.get():
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.board.handle_mouse_navigation(event.pos)
                    continue

                if event.type == pygame.KEYDOWN:
                    # leave insert-mode
                    if event.key == pygame.K_ESCAPE:
                        self.board.handle_exit_insert_mode()
                        run = False
                        break

                    # toggle between insert and mark mode
                    if event.key == pygame.K_m:
                        self.board.handle_toggle_insert_mark()
                        continue

                    # check for navigation keys
                    if event.key in VALID_NAV_EVENTS:
                        if event.key in [pygame.K_h, pygame.K_LEFT]:
                            self.board.handle_key_navigation("left")
                        elif event.key in [pygame.K_l, pygame.K_RIGHT]:
                            self.board.handle_key_navigation("right")
                        elif event.key in [pygame.K_k, pygame.K_UP]:
                            self.board.handle_key_navigation("up")
                        elif event.key in [pygame.K_j, pygame.K_DOWN]:
                            self.board.handle_key_navigation("down")
                        continue

                    # update current cell with valid "solved" value
                    if event.unicode == "?":
                        self.board.handle_hinting_one_value()
                        continue

                    # valid input
                    if event.key in VALID_DIGIT_EVENTS:
                        self.board.handle_cell_input(event.key - 48)
                        continue


if __name__ == "__main__":
    path = "/home/jvh/.local/share/sudoku/nytimes-20260607-sudoku.json"
    level = "easy"

    game = GameLoop(path, level)
    game.run_main_loop()
