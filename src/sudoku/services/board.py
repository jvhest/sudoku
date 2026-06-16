import os

from ..entities.puzzle_grid import Grid

import sudoku.services.drawing as drawing
import sudoku.services.layout as layout
from .save_puzzle import save_puzzle_game

PLAY = 1
SOLVED = 2

NONE = 0
INSERT = 1
MARK = 2

C_W = 80  # was 100
GAP = 1

BASE_COLOR = (69, 71, 90)
BORDER_COLOR = (107, 110, 135)
IMMUTABLE_BG = (69, 71, 90)
RED = (253, 139, 160)
FG_COLOR = (205, 214, 244)
BG_COLOR = (30, 30, 46)
SELECTED_BG = (53, 55, 72)
SELECTED_FG = (205, 214, 244)
CURSOR_FG = (17, 17, 27)
CURSOR_BG = (245, 144, 220)
CURSOR_MARK_BG = (249, 226, 175)


class Board:
    def __init__(self, grid: Grid) -> None:
        self.grid = grid
        self.window = self.main_window()

    def main_window(self) -> drawing.Window:
        # window = drawing.Window(800, 900, BASE_COLOR)
        window = drawing.Window(1900, 1050, BASE_COLOR)

        window.add_font(id="big", fontname="JetBrainsMono Nerd Font", size=50)
        window.add_font(id="medium", fontname="JetBrainsMono Nerd Font", size=36)
        window.add_font(id="small", fontname="JetBrainsMono Nerd Font", size=18)

        layout.init_grid(window, C_W, GAP)
        layout.display_grid(window, self.grid)

        layout.display_message_block(window)
        layout.write_message(window, "mode", "[N]")
        layout.write_message(window, "main", "Start new Sudoku puzzle!")
        window.update()
        return window

    def write_message(self, message: str, id: str = "main") -> None:
        layout.write_message(self.window, id, message)

    def reset_puzzle(self) -> None:
        """Update "current" data_map with original values and display"""
        self.grid.reset_to_start()
        self.grid.set_current_cell(5, 5)
        layout.display_grid(self.window, self.grid)

    def validate_puzzle(self) -> None:
        """Check current board for errors against solution and mark the relevant cell's as error"""
        self.grid.validate()
        self.grid.set_current_cell(5, 5)
        layout.display_grid(self.window, self.grid)

    def handle_key_navigation(self, direction: str) -> None:
        prev_location = self.grid.move_step(direction)
        layout.display_move_in_grid(self.window, self.grid, prev_location)
        self.window.update()

    def handle_mouse_navigation(self, position: tuple[int, int]) -> None:
        new_location = self.window.find_grid_location(position)
        prev_location = self.grid.move_to(new_location[0], new_location[1])
        layout.display_move_in_grid(self.window, self.grid, prev_location)
        self.window.update()

    def handle_exit_insert_mode(self) -> None:
        self.grid.mode = NONE
        layout.display_grid_block(self.window, self.grid, self.grid.curr_row, self.grid.curr_col)
        self.write_message("[N]", "mode")
        self.window.update()

    def handle_toggle_insert_mark(self) -> None:
        self.grid.mode = INSERT if self.grid.mode == MARK else MARK
        layout.display_grid_block(self.window, self.grid, self.grid.curr_row, self.grid.curr_col)
        self.window.update()

    def handle_enter_insert_mode(self) -> None:
        self.grid.mode = INSERT
        layout.display_grid_block(self.window, self.grid, self.grid.curr_row, self.grid.curr_col)
        self.write_message("[I]", "mode")
        self.write_message("", "main")
        self.window.update()

    def handle_hinting_one_value(self) -> None:
        if self.grid.curr_cell.is_mutable():
            self.grid.curr_cell.set_to_solved()
            layout.display_grid_block(self.window, self.grid, self.grid.curr_row, self.grid.curr_col)
            self.window.update()

    def handle_cell_input(self, number: int) -> None:
        if self.grid.curr_cell.is_mutable():
            self.grid.input_value(number)
            layout.display_grid_block(self.window, self.grid, self.grid.curr_row, self.grid.curr_col)
            self.window.update()

    def handle_toggle_source(self) -> None:
        self.grid.source = PLAY if self.grid.source == SOLVED else SOLVED
        layout.display_puzzle(self.window, self.grid)

    def handle_reset_puzzle(self) -> None:
        self.grid.reset_to_start()
        self.grid.source = PLAY
        self.grid.set_current_cell(5, 5)
        layout.display_puzzle(self.window, self.grid)
        layout.write_message(self.window, "main", "Restart Sudoku puzzle!")

    def handle_save_puzzle(self, game_data: dict, game_path: str, level: str) -> None:
        save_puzzle_game(game_data, game_path, level, self.grid)
        file_name = os.path.splitext(os.path.basename(game_path))[0]
        layout.write_message(self.window, "main", f"{file_name}...")

    def handle_validate_puzzle(self) -> None:
        error_count = self.grid.validate()
        self.grid.source = PLAY
        layout.display_puzzle(self.window, self.grid)
        if error_count == 0:
            layout.write_message(self.window, "main", "No errors found.")
        else:
            layout.write_message(self.window, "main", f"{error_count} errors found.")
