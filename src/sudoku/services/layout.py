from dataclasses import dataclass

import pygame

from .drawing import Window, Block

from ..entities.puzzle_grid import Grid


PLAY = 1
SOLVED = 2

NONE = 0
INSERT = 1
MARK = 2

BASE_COLOR = (69, 71, 90)
BORDER_COLOR = (107, 110, 135)
IMMUTABLE_BG = (69, 71, 90)
RED = (253, 139, 160)
FG_COLOR = (205, 214, 244)
BG_COLOR = (30, 30, 46)
BG_COLOR2 = (42, 42, 64)
SELECTED_BG = (53, 55, 72)
SELECTED_FG = (205, 214, 244)
CURSOR_FG = (17, 17, 27)
CURSOR_BG = (245, 144, 220)
CURSOR_MARK_BG = (249, 226, 175)


colorset_cursor_immutable = (SELECTED_FG, BG_COLOR2)
colorset_immutable = (SELECTED_FG, BG_COLOR)
colorset_cursor_normal = (CURSOR_FG, CURSOR_BG)
colorset_cursor_marking = (CURSOR_FG, CURSOR_MARK_BG)
colorset_mutable = (SELECTED_FG, SELECTED_BG)
colorset_warning = (CURSOR_FG, RED)
colorset_error = (CURSOR_FG, RED)


def display_message_block(window: Window) -> None:
    """main message block"""
    x0, y0 = window.total_grid_block.location
    w0 = window.total_grid_block.size[0]
    window.add_message_block("mode", (x0, y0 + w0 + 30), 75, 60, "medium", FG_COLOR, BG_COLOR, "center")
    window.add_message_block("main", (x0 + 85, y0 + w0 + 30), w0 - 85, 60, "medium", FG_COLOR, BG_COLOR, "center-left")


# layout.py
def write_message(
    window: Window,
    message_id: str,
    text: str,
) -> None:
    block = window.message_block[message_id]
    block.fill(block.bgcolor)
    block.write_text(text, block.font_id, block.color, block.align)
    window.update()


def _calculate_ruler(window: Window) -> None:
    window.ruler_x = []
    window.ruler_y = []
    # ruler-x
    for idx in range(1, 10):
        block = window.grid[1][idx]
        window.ruler_x.append(block.location[0])
        if idx == 9:
            window.ruler_x.append(block.location[0] + block.size[0])
    # ruler-y
    for idx in range(1, 10):
        block = window.grid[idx][1]
        window.ruler_y.append(block.location[1])
        if idx == 9:
            window.ruler_y.append(block.location[1] + block.size[1])


# layout.py
def _calculate_total_grid(window: Window) -> None:
    location = window.grid[1][1].location
    width = window.grid[1][1].size[0]
    bottom_right = window.grid[9][9].location
    total_width = bottom_right[0] - location[0] + width
    window.total_grid_block = Block(window, location, total_width, total_width)


# layout.py
def init_grid(window: Window, block_size: int, gap: int) -> None:
    """
    Fill a 10 x 10 grid with Cell objects.

    First row and first column are dummies filled with value -1
    This way the `regular` playing board has indexes from 1..9
    like a real Sudoku!
    """
    window.grid = []

    x0 = (window.width - (8 * (block_size + gap) + 4 + block_size)) // 2
    # y0 = x0
    y0 = 80

    total_offset_y = y0
    for row in range(10):
        if row == 0:
            window.grid.append([None for _ in range(10)])
        else:
            total_offset_x = x0
            window.grid.append([None])
            for col in range(10):
                if col > 0:
                    window.grid[row].append(Block(window, (total_offset_x, total_offset_y), block_size, block_size))

                    gap_col = gap + 2 if col % 3 == 0 else gap
                    total_offset_x += block_size + gap_col

            gap_row = gap + 2 if row % 3 == 0 else gap
            total_offset_y += block_size + gap_row

    _calculate_ruler(window)
    _calculate_total_grid(window)


# layout.py
def write_grid_value(
    block: Block, value: int, font_id: str = "big", color: tuple[int, int, int] = FG_COLOR, align: str = "center"
) -> None:
    block.write_text(str(value) if value > 0 else "", font_id, color, align)


# layout.py
def write_grid_marks(
    block: Block, marks: list[int], font_id: str = "small", color: tuple[int, int, int] = FG_COLOR
) -> None:
    align_list = ["top-left", "top-right", "bottom-right", "bottom-left"]
    if len(marks) > 0:
        for i in range(len(marks)):
            block.write_text(str(marks[i]), font_id, color, align_list[i])


# layout.py
def display_grid_block(window: Window, grid_data: Grid, row: int, col: int) -> None:
    block = window.grid[row][col]
    cell = grid_data[row, col]
    if not cell.is_mutable():
        if row == grid_data.curr_row and col == grid_data.curr_col:
            color, bgcolor = colorset_cursor_immutable
        else:
            color, bgcolor = colorset_immutable
    elif row == grid_data.curr_row and col == grid_data.curr_col:
        if grid_data.mode == INSERT:
            if cell.warning:
                color, bgcolor = colorset_warning
            elif cell.error:
                color, bgcolor = colorset_error
            else:
                color, bgcolor = colorset_cursor_normal
        elif grid_data.mode == MARK:
            color, bgcolor = colorset_cursor_marking
        else:
            color, bgcolor = colorset_mutable
    elif cell.error or cell.warning:
        color, bgcolor = colorset_warning
    else:
        color, bgcolor = colorset_mutable

    block.fill(bgcolor)
    if grid_data.source == PLAY:
        write_grid_value(block, cell.value, color=color)
    else:
        write_grid_value(block, cell.solved_val, color=color)
    write_grid_marks(block, cell.marks, color=color)


# layout.py
def display_puzzle(window: Window, grid_data: Grid):
    """initial display of grid after data loaded"""
    for row in range(1, 10):
        for col in range(1, 10):
            display_grid_block(window, grid_data, row, col)
    window.update()


# layout.py
def display_grid(window: Window, grid_data: Grid):
    """initial display of grid after data loaded"""
    window.total_grid_block.fill(BORDER_COLOR)
    display_puzzle(window, grid_data)


def display_move_in_grid(window: Window, grid_data: Grid, location_new: tuple[int, int] | None) -> None:
    if location_new:
        display_grid_block(window, grid_data, grid_data.curr_row, grid_data.curr_col)
        display_grid_block(window, grid_data, location_new[0], location_new[1])
        window.update()


if __name__ == "__main__":
    window = Window(800, 900, BASE_COLOR)

    init_grid(window, 80, 1)

    display_message_block(window)
    write_message(window, "main", "This is a message")

    window.update()

    run: bool = True
    while run:
        # endless loop until 'q'
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.unicode == "q":
                run = False
                break
