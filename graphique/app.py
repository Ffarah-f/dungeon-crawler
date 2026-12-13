import random

import pygame

from .config import FPS, SCREEN_H, SCREEN_W, TITLE
from .sprites import SpriteSheet


class App:
    def __init__(self, rng=None):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.surface = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        from .screens import Fonts, MenuScreen
        self.fonts = Fonts()
        self.sprites = SpriteSheet()
        self.rng = rng or random.Random()
        self.difficulty = "normal"
        self.running = True
        self.ticks = 0
        self.screen = MenuScreen(self)

    def change(self, screen):
        self.screen = screen

    def step(self, events):
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            else:
                self.screen.handle_event(event)
        self.screen.update()
        self.screen.draw(self.surface)

    def run(self):
        while self.running:
            self.ticks = pygame.time.get_ticks()
            self.step(pygame.event.get())
            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()
