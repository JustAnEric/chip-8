import pygame

DISPLAY_SIZE_WH = (64, 32)
DISPLAY_SIZE = DISPLAY_SIZE_WH[0] * DISPLAY_SIZE_WH[1]
SPRITE_WIDTH = 8
graphical_pixel_scale = (16, 16) # w,h
WINDOW_SIZE = (DISPLAY_SIZE_WH[0] * graphical_pixel_scale[0], DISPLAY_SIZE_WH[1] * graphical_pixel_scale[1])

class Display:
    def __init__(self):
        self.disp_pixels = [0 for i in range(DISPLAY_SIZE)] # either a 0 or a 1 for every pixel (black or white)
        self.window = pygame.display.set_mode(WINDOW_SIZE)

    @property
    def real_disp_pixels(self):
        index = 0
        real = []
        for y in range(DISPLAY_SIZE_WH[1]):
            real.append([])
            for x in range(DISPLAY_SIZE_WH[0]):
                real[-1].append(self.disp_pixels[index])
                index += 1
        return real

    def display_loop(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
            self.frame()

    def draw_pixel(self, x: int, y: int, on: bool = True):
        self.disp_pixels[(y * DISPLAY_SIZE_WH[0]) + (x)] = 0x1 if on else 0x0

    def get_pixel_state(self, x: int, y: int):
        return self.disp_pixels[(y * DISPLAY_SIZE_WH[0]) + (x)]

    def frame(self):
        pixels = self.real_disp_pixels
        for r, pixelrow in enumerate(pixels):
            for c, pixelcol in enumerate(pixelrow):
                pygame.draw.rect(
                    surface=self.window, 
                    color="white" if pixelcol else "black", 
                    rect=(c * graphical_pixel_scale[0], r * graphical_pixel_scale[1], graphical_pixel_scale[0], graphical_pixel_scale[1])
                )
        pygame.display.flip()
