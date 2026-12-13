# personnages et monstres : png exportés depuis Piskel (assets/sprites)
# décor, icônes et boule de feu : dessinés ici en grilles de caractères
import os
import random

import pygame

from .config import SPRITE

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sprites")

PALETTE = {
    "#": (20, 10, 12),                                          # contour
    "K": (6, 4, 6), "k": (30, 22, 24),                          # noir / intérieur sombre
    "W": (228, 222, 200), "w": (165, 156, 138),                 # os / blanc
    "p": (78, 46, 92), "P": (110, 72, 128), "v": (48, 26, 60),  # chauve-souris
    "e": (255, 214, 70),                                        # yeux jaunes
    "N": (128, 74, 30), "n": (86, 48, 18),                      # bois
    "Y": (232, 184, 62), "y": (158, 108, 30),                   # or / métal
    "R": (170, 27, 27), "r": (102, 17, 17), "L": (250, 168, 168),  # rouge (slime)
    "B": (31, 51, 104), "b": (2, 16, 55), "C": (35, 88, 134),  # bleu (mage)
    "S": (190, 198, 214), "s": (110, 118, 138),                 # acier
    "a": (64, 54, 48), "A": (88, 76, 66),                       # pierre
    "F": (222, 170, 93),                                        # peau (même teinte que le mage)
    "c": (120, 190, 255), "l": (230, 245, 255),                 # magie
    "G": (104, 168, 64), "g": (58, 108, 38), "j": (150, 205, 95),  # peau de gobelin
}


def mirror(half):
    return [row + row[::-1] for row in half]


def pad(rows, height=SPRITE):
    width = len(rows[0])
    return rows + ["." * width] * (height - len(rows))


BOLT = [
    "..#bb#..",
    ".#bCCb#.",
    "#bCccCb#",
    "bCclccCb",
    "bCcllcCb",
    "#bCccCb#",
    ".#bCCb#.",
    "..#bb#..",
]
BOLT_2 = [
    "...bb...",
    "..bCCb..",
    ".bCccCb.",
    "bCcllcCb",
    "bCclccCb",
    ".bCccCb.",
    "..bCCb..",
    "...bb...",
]

POTION = pad(["." * 8] * 3 + [
    "......##",
    ".....#nn",
    ".....#nn",
    "......#W",
    ".....#WR",
    "....#WRR",
    "...#RRRR",
    "..#RLRRR",
    "..#RLRRR",
    "..#RRRRR",
    "..#rRRRR",
    "...#rrRR",
    "....####",
], 16)

CROWN = [
    "Y....YY....Y",
    "YY..YYYY..YY",
    "YYYYYYYYYYYY",
    "YCYYYRRYYYCY",
    "yyyyyyyyyyyy",
]

SHIELD = [
    "........",
    "########",
    "#bBBBBBB",
    "#bBBBBYY",
    "#bBBBBYY",
    "#bBBBBYY",
    "#bYYYYYY",
    "#bBBBBYY",
    "#bBBBBYY",
    ".#bBBBYY",
    ".#bBBBYY",
    "..#bBBYY",
    "...#bBYY",
    "....#bBY",
    ".....###",
    "........",
]

SWORD = [
    "............###.",
    "...........#WS#.",
    "..........#WS#..",
    ".........#WS#...",
    "........#WS#....",
    ".......#WS#.....",
    "..##..#WS#......",
    "..#y##WS#.......",
    "...#yS##........",
    "...##y#.........",
    "..#n##y#........",
    ".#n#..#y#.......",
    "#n#....##.......",
    "##..............",
    "................",
    "................",
]


def grid_surface(rows):
    surf = pygame.Surface((len(rows[0]), len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                surf.set_at((x, y), PALETTE[ch])
    return surf


def floor_tile(seed):
    rng = random.Random(seed)
    surf = pygame.Surface((SPRITE, SPRITE))
    surf.fill((40, 25, 2))
    for _ in range(70):
        surf.set_at((rng.randrange(SPRITE), rng.randrange(SPRITE)),
                    rng.choice([(27, 17, 1), (25, 15, 0), (38, 23, 0), (46, 28, 0)]))
    for _ in range(2):  # petites fissures
        x, y = rng.randrange(SPRITE), rng.randrange(SPRITE)
        for _ in range(rng.randint(3, 6)):
            surf.set_at((x % SPRITE, y % SPRITE), (25, 15, 0))
            x += rng.choice((-1, 0, 1))
            y += 1
    return surf


def wall_tile(seed):
    rng = random.Random(seed)
    surf = pygame.Surface((SPRITE, SPRITE))
    surf.fill((18, 12, 8))
    for row in range(4):
        offset = 0 if row % 2 == 0 else -6
        for col in range(3):
            x, y = offset + col * 12, row * 6
            shade = rng.choice([(64, 54, 48), (58, 48, 42), (70, 60, 52)])
            pygame.draw.rect(surf, shade, (x + 1, y + 1, 11, 5))
            pygame.draw.line(surf, (88, 76, 66), (x + 1, y + 1), (x + 11, y + 1))
            pygame.draw.line(surf, (44, 36, 32), (x + 1, y + 5), (x + 11, y + 5))
    return surf


def frames_from_sheet(path):
    sheet = pygame.image.load(path)
    n = sheet.get_width() // SPRITE
    return [sheet.subsurface((i * SPRITE, 0, SPRITE, SPRITE)).copy() for i in range(n)]


# clé utilisée par le jeu -> nom du fichier dans assets/sprites
CHARACTERS = {"mage": "mage2", "slime": "slime_red", "warrior": "warrior", "bat": "bat", "goblin": "goblin",
              "goblin_king": "goblin_king", "skeleton": "skeleton", "slime_king": "slime_king"}


class SpriteSheet:

    # durée d'une image d'animation (ms)
    FRAME_MS = {"mage": 500, "warrior": 500, "bolt": 80, "slime": 250, "slime_king": 250, "bat": 200,
                "skeleton": 400, "goblin": 350, "goblin_king": 450}

    def __init__(self):
        raw = {key: frames_from_sheet(os.path.join(ASSETS, png + ".png")) for key, png in CHARACTERS.items()}
        raw["bolt"] = [grid_surface(BOLT), grid_surface(BOLT_2)]
        raw["floor"] = [floor_tile(i) for i in range(4)]
        raw["wall"] = [wall_tile(i) for i in range(3)]
        icons = {"potion": mirror(POTION), "shield": mirror(SHIELD),
                 "sword": SWORD, "crown": CROWN}
        for key, rows in icons.items():
            raw["icon_" + key] = [grid_surface(rows)]
        self.raw = raw
        self._cache = {}

    def frame(self, key, ticks=0, scale=2, flip=False, ghost=False):
        """Image courante de l'animation `key` au temps `ticks`, agrandie `scale` fois.

        flip : retournée horizontalement ; ghost : grisée et transparente (monstre K.O).
        """
        frames = self.raw[key]
        index = 0 if len(frames) == 1 or ghost else (ticks // self.FRAME_MS.get(key, 300)) % len(frames)
        cache_key = (key, index, scale, flip, ghost)
        if cache_key not in self._cache:
            img = frames[index]
            img = pygame.transform.scale(img, (img.get_width() * scale, img.get_height() * scale))
            if flip:
                img = pygame.transform.flip(img, True, False)
            if ghost:
                img = pygame.transform.grayscale(img)
                img.set_alpha(90)
            self._cache[cache_key] = img
        return self._cache[cache_key]

    def icon(self, key, scale=2):
        return self.frame("icon_" + key, scale=scale)

    def tile(self, key, x, y, scale=2):
        frames = self.raw[key]
        index = (x * 7 + y * 13) % len(frames)
        cache_key = (key, "tile", index, scale)
        if cache_key not in self._cache:
            img = frames[index]
            self._cache[cache_key] = pygame.transform.scale(
                img, (img.get_width() * scale, img.get_height() * scale))
        return self._cache[cache_key]
