import pygame

from ..entities.puzzle_cell import Cell, Mode
from ..entities.puzzle_grid import Grid

# which grid_data is used
PLAY: int = 1
SOLVED: int = 2

C_W = 80  # was 100
WIDTH = 11 * C_W
GAP = 3

VALUE_COLOR = (0, 0, 0)
BG_COLOR = (251, 247, 245)
BG_IMMUTABLE = (230, 230, 230)
FOCUS_COLOR = (255, 218, 0)
FOCUS_MARK_COLOR = (150, 200, 255)
IMMUTABLE_FOCUS = (215, 215, 215)
INVALID_COLOR = (215, 95, 95)
INVALID_FOCUS = (165, 80, 80)
ERROR_FOCUS = (168, 34, 34)
ERROR_COLOR = (190, 35, 35)
LINE_COLOR = (149, 149, 149)

pygame.init()

FONT = pygame.font.SysFont("JetBrainsMono Nerd Font", 50)
FONT_MARKS = pygame.font.SysFont("JetBrainsMono Nerd Font", 18)
FONT_PROB = pygame.font.SysFont("JetBrainsMono Nerd Font", 12)


class BoardDisplay:
    """
    Board has 9 rows and 9 columns of Cell objects.

    The index for rows and columns has a range of 1..9.
    The board is used for visualizing the current state of the SudokuGrid
    """

    def __init__(self, grid: Grid) -> None:
        self.grid = grid
        self.screen = pygame.display.set_mode((WIDTH, WIDTH))
        pygame.display.set_caption("Sudoku")

        self.curr_row: int = 5
        self.curr_col: int = 5
        self.mode = Mode.NONE
        self.source = PLAY

        # add extra display data to every cell in grid
        for row in range(1, 10):
            for col in range(1, 10):
                cell = self.grid[row, col]
                cell.location = (col * C_W + GAP, row * C_W + GAP)
                cell.surface = pygame.Surface((C_W - GAP, C_W - GAP))
                cell.mode = self.mode

        self.draw_board()
        self.display_puzzle()
        pygame.display.flip()

    def toggle_source(self) -> None:
        self.source = PLAY if self.source == SOLVED else SOLVED

    def get_curr_cell(self) -> Cell:
        return self.grid.curr_cell

    # -------------------------------------------------
    # handle display of one individual cell
    # -------------------------------------------------

    def display_cell_background(self, cell: Cell) -> None:
        if self.source == SOLVED:
            bgcolor = BG_COLOR if cell.is_mutable() else BG_IMMUTABLE
        else:
            if cell.error:
                bgcolor = ERROR_FOCUS if cell.is_active_mode() else ERROR_COLOR
            elif cell.invalid:
                bgcolor = INVALID_FOCUS if cell.is_active_mode() else INVALID_COLOR
            else:
                if cell.mode == Mode.INSERT:
                    bgcolor = FOCUS_COLOR if cell.is_mutable() else IMMUTABLE_FOCUS
                elif cell.mode == Mode.MARK:
                    bgcolor = FOCUS_MARK_COLOR if cell.is_mutable() else IMMUTABLE_FOCUS
                else:
                    bgcolor = BG_COLOR if cell.is_mutable() else BG_IMMUTABLE
        cell.surface.fill(bgcolor)
        self.screen.blit(cell.surface, cell.location)

    def display_cell_value(self, cell: Cell) -> None:
        value = cell.play_val if self.source == PLAY else cell.solved_val

        if value != 0:
            self.screen.blit(
                FONT.render(str(value), True, VALUE_COLOR),
                (
                    (cell.location[0] + ((C_W - 30) // 2)),
                    (cell.location[1] + ((C_W - 65) // 2)),
                ),
            )

    def display_cell_marks(self, cell: Cell) -> None:
        for i in range(len(cell.marks)):
            if i == 0:
                xy = ((cell.location[0] + 6), (cell.location[1] + 3))
            elif i == 1:
                xy = ((cell.location[0] + C_W - 20), (cell.location[1] + 3))
            elif i == 2:
                xy = ((cell.location[0] + C_W - 20), (cell.location[1] + C_W - 28))
            else:
                # i == 3
                xy = ((cell.location[0] + 6), (cell.location[1] + C_W - 28))
            self.screen.blit(
                FONT_MARKS.render(str(cell.marks[i]), True, VALUE_COLOR),
                xy,
            )

    def display_cell(self, cell: Cell) -> None:
        """Rewrite complete content of cell with value indicated by mode."""
        self.display_cell_background(cell)
        self.display_cell_value(cell)
        if self.source == PLAY:
            self.display_cell_marks(cell)

    # -------------------------------------------------
    # handle display of the board with all cells in grid
    # -------------------------------------------------

    def display_puzzle(self) -> None:
        for row in range(1, 10):
            for col in range(1, 10):
                self.display_cell(self.grid[row, col])
        pygame.display.update()

    def reset_puzzle(self) -> None:
        """Update "current" data_map with original values and display"""
        self.grid.reset_to_start()
        self.source = PLAY
        self.display_puzzle()
        self.curr_row = 5
        self.curr_col = 5

    def validate_puzzle(self) -> None:
        """Check "current" data_map for errors against solution
        and mark the relevant cell's as error"""
        self.grid.validate()
        self.source = PLAY
        self.display_puzzle()
        self.curr_row = 5
        self.curr_col = 5

    def draw_board(self) -> None:
        """Draw 10 horizontal and 10 vertical lines."""
        self.screen.fill(BG_COLOR)
        for i in range(0, 10):
            if i % 3 == 0:
                pygame.draw.line(  # vertical line
                    self.screen,
                    LINE_COLOR,
                    (C_W + C_W * i, C_W),
                    (C_W + C_W * i, 10 * C_W),
                    6,
                )
                pygame.draw.line(  # horizontal line
                    self.screen,
                    LINE_COLOR,
                    (C_W, C_W + C_W * i),
                    (10 * C_W, C_W + C_W * i),
                    6,
                )
            pygame.draw.line(  # vertical line
                self.screen,
                LINE_COLOR,
                (C_W + C_W * i, C_W),
                (C_W + C_W * i, 10 * C_W),
                1,
            )
            pygame.draw.line(  # horizontal line
                self.screen,
                LINE_COLOR,
                (C_W, C_W + C_W * i),
                (10 * C_W, C_W + C_W * i),
                1,
            )
