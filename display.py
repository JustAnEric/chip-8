import pygame, array
from events import EventDispatcher

DISPLAY_SIZE_WH = (64, 32)
DISPLAY_SIZE = DISPLAY_SIZE_WH[0] * DISPLAY_SIZE_WH[1]
SPRITE_WIDTH = 8
graphical_pixel_scale = (16, 16) # w,h
WINDOW_SIZE = (DISPLAY_SIZE_WH[0] * graphical_pixel_scale[0], DISPLAY_SIZE_WH[1] * graphical_pixel_scale[1])

class Display:
    def __init__(self, events: EventDispatcher):
        pygame.init()
        self.events = events
        self.disp_pixels = [0] * DISPLAY_SIZE # either a 0 or a 1 for every pixel (black or white)
        self.window = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("Chipmaster-Pythonista 8")
        pygame.display.set_allow_screensaver(False)
        self.clock = pygame.time.Clock()
        self.dt = 0.0
        self.timers = [0, 0] # delay, sound
        self.timers_blocked = False

        self.pc = 0x0
        self.stack = []
        self.total_instructions = 0

        self.game_paused = False
        self.game_speed_multiplier = 1.0
        self.optimal_game_speed_multiplier = 1.0
        self.game_speed_multiplier_step = 0.25

        self.keybindings = {
            0: pygame.K_x,
            1: pygame.K_1,
            2: pygame.K_2,
            3: pygame.K_3,
            4: pygame.K_q,
            5: pygame.K_w,
            6: pygame.K_e,
            7: pygame.K_a,
            8: pygame.K_s,
            9: pygame.K_d,
            10: pygame.K_z,
            11: pygame.K_c,
            12: pygame.K_4,
            13: pygame.K_r,
            14: pygame.K_f,
            15: pygame.K_v
        }
        self.keys_held = [False] * 16
        self.sound = self.create_square_wave()
        self.debugging_overlay_shown = False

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

    def debugging_overlay(self):
        font = pygame.font.SysFont("Arial", 12)
        text_surface = font.render(f"pc {hex(self.pc)} | dt {self.dt} | tb is {self.timers_blocked} | fps {self.clock.get_fps() :.2f} | stack {str([hex(i) for i in self.stack]).replace('\'', '')} | total instructions: {self.total_instructions}", True, (255, 0, 0))
        text_rect = text_surface.get_rect(bottomleft=(0, pygame.display.get_window_size()[1]))
        self.window.blit(text_surface, text_rect)

    def paused_overlay(self):
        dw = pygame.display.get_window_size()[0]
        pygame.draw.rect(self.window, color="blue", rect=(dw - 80, 0, 80, 80))
        pygame.draw.rect(self.window, color="white", rect=(dw - (80/2) - 20, 10, 10, 60))
        pygame.draw.rect(self.window, color="white", rect=(dw - (80/2) + 10, 10, 10, 60))

    def game_speed_overlay(self):
        dw, dh = pygame.display.get_window_size()
        font = pygame.font.SysFont("Arial", 32)
        text_surface = font.render(f"timer * {self.game_speed_multiplier}", True, (255, 0, 0))
        text_rect = text_surface.get_rect(bottomright=(dw,dh))
        self.window.blit(text_surface, text_rect)

    def display_loop(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_DELETE:
                        # delete key overrides to display debugging overlay
                        self.debugging_overlay_shown = True
                        continue
                    if event.key == pygame.K_SPACE:
                        # space key override
                        self.game_paused = not self.game_paused
                        continue
                    if event.key == pygame.K_LEFT:
                        # slow override
                        if (self.game_speed_multiplier - self.game_speed_multiplier_step) < 0:
                            continue
                        self.game_speed_multiplier -= self.game_speed_multiplier_step
                        continue
                    if event.key == pygame.K_RIGHT:
                        # ff override
                        self.game_speed_multiplier += self.game_speed_multiplier_step
                        continue
                    for key in self.keybindings:
                        pressed = event.key == self.keybindings[key]
                        if not pressed: continue
                        self.keys_held[key] = True
                if event.type == pygame.KEYUP:
                    if event.key == pygame.K_DELETE:
                        self.debugging_overlay_shown = False
                        continue
                    for key in self.keybindings:
                        pressed = event.key == self.keybindings[key]
                        if not pressed: continue
                        self.keys_held[key] = False
                        self.events.dispatch('key_press', key)


            self.frame()
            self.dt = self.clock.tick(60)
            if self.delay_timer > 0 and not self.timers_blocked:
                self.delay_timer -= 1
            if self.sound_timer > 0 and not self.timers_blocked:
                self.sound_timer -= 1
                if not pygame.mixer.get_busy():
                    self.sound.play()

    @property
    def delay_timer(self):
        return self.timers[0]

    @property
    def sound_timer(self):
        return self.timers[1]

    @delay_timer.setter
    def delay_timer(self, value):
        if value < 0:
            self.timers[0] = 0
        else:
            self.timers[0] = value

    @sound_timer.setter
    def sound_timer(self, value):
        if value < 0:
            self.timers[1] = 0
        else:
            self.timers[1] = value

    def create_square_wave(self, frequency=440, duration=1.0, volume=0.2, sr=44100):
        amplitude = int(32767 * volume)
        period = int(sr / frequency)
        half_period = period // 2
        cycle = [amplitude] * half_period + [-amplitude] * (period - half_period)
        total_samples = int(sr * duration)
        repeats = total_samples // period
        samples = array.array("h", cycle * repeats)
        return pygame.mixer.Sound(buffer=samples)

    def draw_pixel(self, x: int, y: int, on: bool = True):
        if ((y * DISPLAY_SIZE_WH[0]) + (x)) >= len(self.disp_pixels):
            return 0x0
        self.disp_pixels[(y * DISPLAY_SIZE_WH[0]) + (x)] = 0x1 if on else 0x0

    def clear_display(self):
        self.disp_pixels = [0] * DISPLAY_SIZE
        return True

    def get_pixel_state(self, x: int, y: int):
        if ((y * DISPLAY_SIZE_WH[0]) + (x)) >= len(self.disp_pixels):
            return 0x0
        return self.disp_pixels[(y * DISPLAY_SIZE_WH[0]) + (x)]

    def frame(self):
        for i, pixel in enumerate(self.disp_pixels):
            r = i // DISPLAY_SIZE_WH[0]
            c = i % DISPLAY_SIZE_WH[0]
            pygame.draw.rect(
                surface=self.window, 
                color="white" if pixel else "black", 
                rect=(c * graphical_pixel_scale[0], r * graphical_pixel_scale[1], graphical_pixel_scale[0], graphical_pixel_scale[1])
            )
        if self.debugging_overlay_shown:
            self.debugging_overlay()
        if self.game_paused:
            self.paused_overlay()
        if self.game_speed_multiplier != self.optimal_game_speed_multiplier:
            self.game_speed_overlay()
        pygame.display.flip()
