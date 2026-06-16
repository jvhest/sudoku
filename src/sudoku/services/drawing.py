from dataclasses import dataclass

import pygame
# from pygame.locals import Rect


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


# layout.py
class Block:
    def __init__(self, window: "Window", location: tuple[int, int], width: int, height: int) -> None:
        self.window = window
        self.location = location
        self.size = (width, height)
        self.font_id: str = ""
        self.color: tuple[int, int, int]
        self.bgcolor: tuple[int, int, int]
        self.align: str = ""

    def fill(self, bgcolor: tuple[int, int, int]) -> None:
        pygame.draw.rect(self.window.screen, bgcolor, (self.location, self.size))

    # layout.py
    def _align_number(self, text_img, position) -> tuple[int, int]:
        """Position:
        top-left, top-right, bottom_right,
        bottom-left, center, center-left
        """
        margin = 2
        x0, y0 = self.location
        w0, h0 = self.size
        w1, h1 = text_img.get_size()
        if position == "top-left":
            return (x0 + margin, y0 + margin)
        elif position == "top-right":
            return (x0 + w0 - w1 - margin, y0 + margin)
        elif position == "bottom-right":
            return (x0 + w0 - w1 - margin, y0 + h0 - h1 - margin)
        elif position == "bottom-left":
            return (x0 + margin, y0 + h0 - h1 - margin)
        elif position == "center":
            return ((x0 + (w0 - w1) // 2), (y0 + (h0 - h1) // 2))
        elif position == "center-left":
            offset = (h0 - h1) // 2
            return ((x0 + offset * 2), (y0 + offset))
        else:
            print(f"ERROR in Align: {position} defaulted to 'center'")
            return ((x0 + (w0 - w1) // 2), (y0 + (h0 - h1) // 2))

    # layout.py
    # def rectangle(block: BlockInfo) -> Rect:
    #     return Rect(block.location, (block.width, block.height))

    # drawing.py
    def write_text(self, text: str, font_id: str, color: tuple[int, int, int], align: str) -> None:
        text_img = self.window.font[font_id].render(text, True, color)
        self.window.screen.blit(text_img, self._align_number(text_img, align))


# drawing.py
class Window:
    def __init__(self, width: int, height: int, bgcolor: tuple[int, int, int]) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        self.width = width
        self.height = height
        self.bgcolor = bgcolor
        self.font = {}
        self.message_block = {}
        self.grid = []
        self.total_grid_block: Block
        self.ruler_x = []
        self.ruler_y = []

        self.screen.fill(bgcolor)

    # drawing.py
    def add_font(self, id: str, fontname: str, size: int, bold: bool = False, italic: bool = False) -> None:
        self.font[id] = pygame.font.SysFont(fontname, size, bold, italic)

    def add_message_block(
        self,
        id: str,
        location: tuple[int, int],
        width: int,
        height: int,
        font_id: str,
        color: tuple[int, int, int],
        bgcolor: tuple[int, int, int],
        align: str,
    ) -> None:
        self.message_block[id] = Block(self, location, width, height)
        self.message_block[id].color = color
        self.message_block[id].bgcolor = bgcolor
        self.message_block[id].font_id = font_id
        self.message_block[id].align = align

    # drawing.py
    def update(self) -> None:
        pygame.display.update()
        pygame.display.flip()

    # layout.py
    def find_grid_location(self, mouse_click: tuple[int, int]) -> tuple[int, int]:
        """Convert mouse-click coordinates to grid-position"""
        col = [idx for idx, val in enumerate(self.ruler_x) if mouse_click[0] <= val]
        col = 9 if col == [] else (1 if col[0] == 0 else col[0])
        row = [idx for idx, val in enumerate(self.ruler_y) if mouse_click[1] <= val]
        row = 9 if row == [] else (1 if row[0] == 0 else row[0])
        return (row, col)


if __name__ == "__main__":
    pass

    #
    #
    #
    # window = Window(800, 900, (69, 71, 90))
    #
    # window.add_font(id="big", fontname="JetBrainsMono Nerd Font", size=50)
    # window.add_font(id="medium", fontname="JetBrainsMono Nerd Font", size=36)
    # window.add_font(id="small", fontname="JetBrainsMono Nerd Font", size=18)
    #
    # window.add_message_block("test", (35, 750), 600, 60)
    # msg = window.get_message_block("test")
    # msg.fill((0, 0, 255))
    # msg.write_text("This is a message", font_id="medium", color=(255, 255, 255), align="center-left")
    #
    # window.update()
    #
    # run: bool = True
    # while run:
    #     # endless loop until 'q'
    #     for event in pygame.event.get():
    #         if event.type == pygame.KEYDOWN and event.unicode == "q":
    #             run = False
    #             break
