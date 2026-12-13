from abc import ABC, abstractmethod
import pygame
from jeu.arena import Arena
from jeu.commands import AttackCommand, DefendCommand, PotionCommand, SpecialCommand
from jeu.config import DIFFICULTIES, NB_WAVES, SHOP
from jeu.factories import HERO_FACTORIES
from .config import (ARENA_BOTTOM, ARENA_TOP, BLUE, CARD, CARD_ON, EDGE, GOLD, GREEN, MONSTER_SPRITES,
                     MUTED, RED, SCREEN_H, SCREEN_W, TEXT, TITLE)
from .effects import EffectsLayer

UP = (pygame.K_UP, pygame.K_z, pygame.K_w)
DOWN = (pygame.K_DOWN, pygame.K_s)
LEFT = (pygame.K_LEFT, pygame.K_q, pygame.K_a)
RIGHT = (pygame.K_RIGHT, pygame.K_d, pygame.K_TAB)
CONFIRM = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
NUMBER_KEYS = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3, pygame.K_5: 4, pygame.K_6: 5,
               pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2, pygame.K_KP4: 3, pygame.K_KP5: 4,
               pygame.K_KP6: 5}
HERO_SPRITES = {"Mage": "mage", "Guerrier": "warrior"}


def sprite_key(character):
    if character.is_hero:
        return HERO_SPRITES[character.title]
    return MONSTER_SPRITES.get(character.kind, "slime")



def draw_text(surface, font, text, pos, color=TEXT, center=False, shadow=True):
    img = font.render(text, True, color)
    x, y = pos
    if center:
        x -= img.get_width() // 2
    if shadow:
        surface.blit(font.render(text, True, (15, 8, 8)), (x + 2, y + 2))
    surface.blit(img, (x, y))
    return img.get_width()


def draw_bar(surface, rect, value, maximum, color):
    pygame.draw.rect(surface, (20, 10, 12), rect.inflate(4, 4))
    pygame.draw.rect(surface, (60, 40, 35), rect)
    if maximum and value > 0:
        inner = rect.copy()
        inner.width = max(1, int(rect.width * value / maximum))
        pygame.draw.rect(surface, color, inner)


def draw_card(surface, rect, on=False, disabled=False):
    pygame.draw.rect(surface, CARD_ON if on else CARD, rect, border_radius=8)
    pygame.draw.rect(surface, GOLD if on else EDGE, rect, 3, border_radius=8)
    if disabled:
        veil = pygame.Surface(rect.size, pygame.SRCALPHA)
        veil.fill((0, 0, 0, 110))
        surface.blit(veil, rect.topleft)


class Fonts:
    def __init__(self):
        self.title = pygame.font.Font(None, 92)
        self.big = pygame.font.Font(None, 48)
        self.normal = pygame.font.Font(None, 32)
        self.small = pygame.font.Font(None, 24)



class Screen(ABC):
    def __init__(self, app):
        self.app = app

    @property
    def fonts(self):
        return self.app.fonts

    @property
    def sprites(self):
        return self.app.sprites

    @abstractmethod
    def handle_event(self, event): ...

    def update(self):
        pass

    @abstractmethod
    def draw(self, surface): ...

    def draw_background(self, surface, walls=2):
        size = 48
        for y in range(SCREEN_H // size + 1):
            for x in range(SCREEN_W // size + 1):
                key = "wall" if y < walls else "floor"
                surface.blit(self.sprites.tile(key, x, y), (x * size, y * size))


class ButtonScreen(Screen):

    top = 300

    def __init__(self, app):
        super().__init__(app)
        self.selected = 0

    def labels(self):
        return []

    def activate(self, index):
        raise NotImplementedError

    def adjust(self, index, step):
        pass

    def back(self):
        pass

    def rects(self):
        w, h, gap = 360, 58, 18
        return [pygame.Rect((SCREEN_W - w) // 2, self.top + i * (h + gap), w, h)
                for i in range(len(self.labels()))]

    def handle_event(self, event):
        rects = self.rects()
        if event.type == pygame.KEYDOWN:
            if event.key in UP:
                self.selected = (self.selected - 1) % len(rects)
            elif event.key in DOWN:
                self.selected = (self.selected + 1) % len(rects)
            elif event.key in LEFT:
                self.adjust(self.selected, -1)
            elif event.key in RIGHT:
                self.adjust(self.selected, 1)
            elif event.key in CONFIRM:
                self.activate(self.selected)
            elif event.key == pygame.K_ESCAPE:
                self.back()
        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(rects):
                if r.collidepoint(event.pos):
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(rects):
                if r.collidepoint(event.pos):
                    self.selected = i
                    self.activate(i)

    def draw_buttons(self, surface):
        for i, (label, r) in enumerate(zip(self.labels(), self.rects())):
            draw_card(surface, r, on=i == self.selected)
            draw_text(surface, self.fonts.normal, label, (r.centerx, r.y + 18),
                      GOLD if i == self.selected else TEXT, center=True)


class MenuScreen(ButtonScreen):
    def labels(self):
        return ["Jouer", "Paramètres", "Quitter"]

    def activate(self, index):
        if index == 0:
            self.app.change(HeroSelectScreen(self.app))
        elif index == 1:
            self.app.change(SettingsScreen(self.app))
        else:
            self.app.running = False

    def draw(self, surface):
        self.draw_background(surface, walls=0)
        draw_text(surface, self.fonts.title, TITLE.upper(), (SCREEN_W // 2, 120), GOLD, center=True)
        draw_text(surface, self.fonts.normal, "Survivez à 8 vagues et battez le Roi Slime",
                  (SCREEN_W // 2, 200), TEXT, center=True)
        self.draw_buttons(surface)
        draw_text(surface, self.fonts.small, "Flèches + Entrée, ou la souris", (SCREEN_W // 2, SCREEN_H - 40),
                  MUTED, center=True)


class SettingsScreen(ButtonScreen):
    def labels(self):
        return [f"Difficulté :  < {self.app.difficulty} >", "Retour"]

    def adjust(self, index, step):
        if index == 0:
            names = list(DIFFICULTIES)
            self.app.difficulty = names[(names.index(self.app.difficulty) + step) % len(names)]

    def activate(self, index):
        if index == 0:
            self.adjust(0, 1)
        else:
            self.back()

    def back(self):
        self.app.change(MenuScreen(self.app))

    def draw(self, surface):
        self.draw_background(surface, walls=0)
        draw_text(surface, self.fonts.big, "Paramètres", (SCREEN_W // 2, 150), GOLD, center=True)
        d = DIFFICULTIES[self.app.difficulty]
        info = f"{d['hp']:+} PV max, {d['gold']} or au départ"
        if d["monster_atk"]:
            info += f", monstres +{d['monster_atk']} ATQ"
        draw_text(surface, self.fonts.normal, info, (SCREEN_W // 2, 220), TEXT, center=True)
        self.draw_buttons(surface)


class HeroSelectScreen(Screen):

    def __init__(self, app):
        super().__init__(app)
        self.name = ""
        self.selected = 0
        self.factories = list(HERO_FACTORIES.values())

    def cards(self):
        w, h, gap = 380, 330, 40
        x0 = (SCREEN_W - 2 * w - gap) // 2
        return [pygame.Rect(x0 + i * (w + gap), 200, w, h) for i in range(2)]

    def start(self):
        arena = Arena(self.name.strip() or "Héros", self.factories[self.selected], self.app.difficulty,
                      rng=self.app.rng)
        self.app.change(CombatScreen(self.app, arena))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB):
                self.selected = 1 - self.selected
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.start()
            elif event.key == pygame.K_ESCAPE:
                self.app.change(MenuScreen(self.app))
            elif event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif event.unicode and event.unicode.isprintable() and len(self.name) < 12:
                self.name += event.unicode
        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.cards()):
                if r.collidepoint(event.pos):
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.cards()):
                if r.collidepoint(event.pos):
                    self.selected = i
                    self.start()

    def draw(self, surface):
        self.draw_background(surface, walls=0)
        draw_text(surface, self.fonts.big, "Choisissez votre héros", (SCREEN_W // 2, 50), GOLD, center=True)
        field = pygame.Rect(SCREEN_W // 2 - 180, 115, 360, 50)
        draw_card(surface, field, on=True)
        cursor = "_" if (self.app.ticks // 400) % 2 else ""
        draw_text(surface, self.fonts.normal, (self.name or "Tapez un nom") + cursor,
                  (field.centerx, field.y + 14), TEXT if self.name else MUTED, center=True)
        for i, (factory, r) in enumerate(zip(self.factories, self.cards())):
            hero = factory.create_hero("?")
            draw_card(surface, r, on=i == self.selected)
            img = self.sprites.frame(HERO_SPRITES[factory.title], self.app.ticks, scale=5)
            surface.blit(img, (r.centerx - img.get_width() // 2, r.y + 10))
            draw_text(surface, self.fonts.big, factory.title, (r.centerx, r.y + 135), GOLD, center=True)
            draw_text(surface, self.fonts.small, f"PV {hero.max_hp}   ATQ {hero.attack}   DEF {hero.defense}",
                      (r.centerx, r.y + 185), TEXT, center=True)
            draw_text(surface, self.fonts.small, f"Arme : {hero.weapon.name}", (r.centerx, r.y + 215),
                      MUTED, center=True)
            draw_text(surface, self.fonts.small, f"Spécial : {hero.special.name}", (r.centerx, r.y + 255),
                      BLUE, center=True)
            draw_text(surface, self.fonts.small, hero.special.description, (r.centerx, r.y + 283),
                      MUTED, center=True)
        draw_text(surface, self.fonts.small, "Gauche/Droite pour choisir, Entrée pour commencer",
                  (SCREEN_W // 2, SCREEN_H - 50), MUTED, center=True)


class CombatScreen(Screen):
    ACTIONS = ["Attaquer", "Spécial", "Potion", "Se défendre"]

    def __init__(self, app, arena):
        super().__init__(app)
        self.arena = arena
        self.effects = EffectsLayer(arena.bus, lambda: self.app.ticks)
        self.target = 0
        self.positions = {}


    def layout(self):
        pos = {id(self.arena.hero): (210, 360)}
        monsters = self.arena.wave.monsters
        spacing = 150 if len(monsters) > 2 else 190
        x0 = 700 - spacing * (len(monsters) - 1) // 2
        for i, m in enumerate(monsters):
            pos[id(m)] = (x0 + i * spacing, 360 if i % 2 == 0 else 330)
        return pos

    def scale_of(self, character):
        if character.is_hero:
            return 6
        return 7 if character.max_hp >= 20 else 5

    def center_of(self, character):
        p = self.positions.get(id(character))
        if p is None:
            return None
        return p[0], p[1] - 12 * self.scale_of(character)

    def monster_rect(self, monster):
        x, y = self.positions[id(monster)]
        size = 24 * self.scale_of(monster)
        return pygame.Rect(x - size // 2, y - size, size, size)

    def button_rects(self):
        w, h, gap = 220, 70, 12
        return [pygame.Rect(16 + (i % 2) * (w + gap), ARENA_BOTTOM + 30 + (i // 2) * (h + gap), w, h)
                for i in range(4)]


    def alive_index(self, monster):
        alive = self.arena.monsters
        return alive.index(monster) if monster in alive else None

    def act(self, index):
        if self.effects.busy() or self.arena.phase != "combat":
            return
        hero = self.arena.hero
        alive = self.arena.monsters
        self.target = min(self.target, len(alive) - 1)
        command = [AttackCommand(self.target), SpecialCommand(self.target), PotionCommand(),
                   DefendCommand()][index]
        if index == 1 and not hero.special_ready:
            return
        self.arena.play(command)
        alive = self.arena.monsters
        self.target = min(self.target, max(0, len(alive) - 1))

    def handle_event(self, event):
        alive = self.arena.monsters
        if event.type == pygame.KEYDOWN:
            if event.key in NUMBER_KEYS and NUMBER_KEYS[event.key] < 4:
                self.act(NUMBER_KEYS[event.key])
            elif event.key in LEFT and alive:
                self.target = (self.target - 1) % len(alive)
            elif event.key in RIGHT and alive:
                self.target = (self.target + 1) % len(alive)
            elif event.key in CONFIRM:
                self.act(0)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(self.button_rects()):
                if r.collidepoint(event.pos):
                    self.act(i)
                    return
            for m in self.arena.wave.monsters:
                if id(m) in self.positions and self.monster_rect(m).collidepoint(event.pos):
                    index = self.alive_index(m)
                    if index is not None:
                        self.target = index

    def update(self):
        self.effects.update()
        if self.effects.busy():
            return
        if self.arena.phase == "shop":
            self.app.change(ShopScreen(self.app, self.arena))
        elif self.arena.finished:
            self.app.change(EndScreen(self.app, self.arena))


    def draw(self, surface):
        a, h = self.arena, self.arena.hero
        self.positions = self.layout()
        self.draw_background(surface)
        self.draw_top_bar(surface)
        alive = a.monsters
        target = alive[self.target] if alive and self.target < len(alive) else None
        for character in [h] + a.wave.monsters:
            self.draw_character(surface, character, character is target)
        self.effects.draw(surface, self.sprites, self.center_of, self.fonts.big)
        self.draw_panel(surface)

    def draw_top_bar(self, surface):
        a, h = self.arena, self.arena.hero
        bar = pygame.Rect(0, 0, SCREEN_W, ARENA_TOP)
        pygame.draw.rect(surface, (25, 16, 12), bar)
        pygame.draw.line(surface, EDGE, (0, ARENA_TOP), (SCREEN_W, ARENA_TOP), 3)
        draw_text(surface, self.fonts.normal, f"VAGUE {a.wave.number}/{NB_WAVES}", (16, 12), GOLD)
        draw_text(surface, self.fonts.normal, f"Or : {h.gold}", (230, 12), GOLD)
        surface.blit(self.sprites.icon("potion", 1), (360, 10))
        draw_text(surface, self.fonts.normal, f"x {h.potions}", (390, 12))
        draw_text(surface, self.fonts.normal, f"Arme : {h.weapon.name}", (480, 12), MUTED)
        draw_text(surface, self.fonts.small, f"Score {a.scores.score}", (SCREEN_W - 110, 16), MUTED)

    def draw_character(self, surface, c, targeted):
        x, y = self.positions[id(c)]
        dx, dy = self.effects.offset(c)
        hp = self.effects.hp(c)
        dead = hp <= 0
        scale = self.scale_of(c)
        img = self.sprites.frame(sprite_key(c), self.app.ticks, scale=scale, flip=not c.is_hero, ghost=dead)
        shadow = pygame.Rect(0, 0, img.get_width() * 0.7, 14)
        shadow.center = (x, y - 4)
        pygame.draw.ellipse(surface, (30, 18, 12), shadow)
        surface.blit(img, (x - img.get_width() // 2 + dx, y - img.get_height() + dy))
        top = y - img.get_height() - 46
        name = c.name if not c.is_hero else f"{c.name} le {c.title.lower()}"
        draw_text(surface, self.fonts.small, name, (x, top), GOLD if targeted else TEXT, center=True)
        if dead:
            draw_text(surface, self.fonts.normal, "K.O", (x, top + 20), RED, center=True)
        else:
            bar = pygame.Rect(x - 60, top + 22, 120, 12)
            draw_bar(surface, bar, hp, c.max_hp, GREEN if c.is_hero else RED)
            draw_text(surface, self.fonts.small, f"{hp}/{c.max_hp}", (x, top + 36), TEXT, center=True)
        notes = []
        if not dead and not c.is_hero and c.enraged:
            notes.append(("EN RAGE", RED))
        if not dead and not c.is_hero and c.charging:
            notes.append(("prépare un coup !", GOLD))
        if not dead and str(c.condition) != "normal":
            notes.append((str(c.condition), BLUE))
        for i, (text, color) in enumerate(notes):
            draw_text(surface, self.fonts.small, text, (x, y + 8 + 20 * i), color, center=True)
        if targeted and not self.effects.busy():
            bob = (self.app.ticks // 250) % 2 * 4
            tip = (x, top - 8 + bob)
            pygame.draw.polygon(surface, GOLD, [(tip[0] - 10, tip[1] - 14), (tip[0] + 10, tip[1] - 14), tip])

    def draw_panel(self, surface):
        h = self.arena.hero
        panel = pygame.Rect(0, ARENA_BOTTOM, SCREEN_W, SCREEN_H - ARENA_BOTTOM)
        pygame.draw.rect(surface, (25, 16, 12), panel)
        pygame.draw.line(surface, EDGE, (0, ARENA_BOTTOM), (SCREEN_W, ARENA_BOTTOM), 3)
        draw_text(surface, self.fonts.small, "Touches 1-4 ou clic.  Gauche/Droite ou clic sur un monstre : cible",
                  (16, ARENA_BOTTOM + 8), MUTED)
        special = h.special.name + ("" if h.special_ready else f" ({h.cooldown})")
        labels = ["Attaquer", special, f"Potion ({h.potions})", "Se défendre"]
        disabled = [False, not h.special_ready, h.potions == 0, False]
        busy = self.effects.busy()
        mouse = pygame.mouse.get_pos() if pygame.display.get_init() else (-1, -1)
        for i, r in enumerate(self.button_rects()):
            draw_card(surface, r, on=r.collidepoint(mouse) and not disabled[i], disabled=disabled[i] or busy)
            draw_text(surface, self.fonts.small, str(i + 1), (r.x + 10, r.y + 8), MUTED)
            draw_text(surface, self.fonts.normal, labels[i], (r.centerx, r.y + 25), TEXT, center=True)
        log = pygame.Rect(490, ARENA_BOTTOM + 30, SCREEN_W - 506, SCREEN_H - ARENA_BOTTOM - 46)
        pygame.draw.rect(surface, (14, 9, 8), log, border_radius=6)
        lines = self.arena.journal.lines[-7:]
        for i, line in enumerate(lines):
            color = TEXT if i == len(lines) - 1 else MUTED
            draw_text(surface, self.fonts.small, line[:62], (log.x + 10, log.y + 8 + i * 22), color,
                      shadow=False)


class ShopScreen(Screen):
    def __init__(self, app, arena):
        super().__init__(app)
        self.arena = arena
        self.selected = 0

    def rects(self):
        return [pygame.Rect(400, 150 + i * 66, 520, 56) for i in range(len(SHOP) + 1)]

    def activate(self, index):
        if index < len(SHOP):
            self.arena.buy(SHOP[index][0])
        else:
            self.arena.next_wave()
            self.app.change(CombatScreen(self.app, self.arena))

    def handle_event(self, event):
        rects = self.rects()
        if event.type == pygame.KEYDOWN:
            if event.key in UP:
                self.selected = (self.selected - 1) % len(rects)
            elif event.key in DOWN:
                self.selected = (self.selected + 1) % len(rects)
            elif event.key in CONFIRM:
                self.activate(self.selected)
            elif event.key in NUMBER_KEYS:
                self.selected = NUMBER_KEYS[event.key]
                self.activate(self.selected)
        elif event.type == pygame.MOUSEMOTION:
            for i, r in enumerate(rects):
                if r.collidepoint(event.pos):
                    self.selected = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, r in enumerate(rects):
                if r.collidepoint(event.pos):
                    self.selected = i
                    self.activate(i)

    def draw(self, surface):
        a, h = self.arena, self.arena.hero
        self.draw_background(surface, walls=0)
        draw_text(surface, self.fonts.big, f"Boutique - vague {a.wave.number} terminée !",
                  (SCREEN_W // 2, 30), GOLD, center=True)
        # le héros et ses infos, à gauche
        img = self.sprites.frame(HERO_SPRITES[h.title], self.app.ticks, scale=7)
        surface.blit(img, (190 - img.get_width() // 2, 120))
        info = [f"PV {h.hp}/{h.max_hp}", f"ATQ {h.attack}   DEF {h.defense}", f"Potions : {h.potions}",
                f"Or : {h.gold}"]
        for i, line in enumerate(info):
            draw_text(surface, self.fonts.normal, line, (190, 310 + i * 34), GOLD if i == 3 else TEXT, center=True)
        draw_text(surface, self.fonts.small, h.weapon.name, (190, 460), BLUE, center=True)
        icons = {"potion": "potion", "feu": "sword", "affute": "sword", "givre": "sword", "armure": "shield"}
        for i, r in enumerate(self.rects()):
            on = i == self.selected
            if i < len(SHOP):
                key, label, price = SHOP[i]
                draw_card(surface, r, on=on, disabled=h.gold < price)
                surface.blit(self.sprites.icon(icons[key], 2), (r.x + 12, r.y + 12))
                font = self.fonts.normal if self.fonts.normal.size(label)[0] < r.width - 160 else self.fonts.small
                draw_text(surface, font, label, (r.x + 60, r.y + 16 + (font is self.fonts.small) * 3),
                          GOLD if on else TEXT)
                draw_text(surface, self.fonts.normal, f"{price} or", (r.right - 80, r.y + 16), GOLD)
            else:
                draw_card(surface, r, on=on)
                draw_text(surface, self.fonts.normal, f"Combattre la vague {a.wave.number + 1} >",
                          (r.centerx, r.y + 16), GOLD if on else TEXT, center=True)
        if a.journal.lines:
            draw_text(surface, self.fonts.small, a.journal.lines[-1], (SCREEN_W // 2, SCREEN_H - 40),
                      MUTED, center=True)


class EndScreen(Screen):
    def __init__(self, app, arena):
        super().__init__(app)
        self.arena = arena

    def handle_event(self, event):
        if (event.type == pygame.KEYDOWN and event.key in CONFIRM + (pygame.K_ESCAPE,)) or \
                (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
            self.app.change(MenuScreen(self.app))

    def draw(self, surface):
        a = self.arena
        won = a.phase == "won"
        self.draw_background(surface, walls=0)
        draw_text(surface, self.fonts.title, "VICTOIRE !" if won else "DÉFAITE...",
                  (SCREEN_W // 2, 110), GOLD if won else RED, center=True)
        key = HERO_SPRITES[a.hero.title]
        img = self.sprites.frame(key, self.app.ticks, scale=6, ghost=not won)
        surface.blit(img, (SCREEN_W // 2 - img.get_width() // 2, 200))
        if won:
            crown = self.sprites.icon("crown", 6)
            surface.blit(crown, (SCREEN_W // 2 - crown.get_width() // 2, 212))
        lines = [f"Vague atteinte : {a.wave.number}/{NB_WAVES}",
                 f"Monstres vaincus : {a.scores.kills}", f"Score : {a.scores.score}"]
        for i, line in enumerate(lines):
            draw_text(surface, self.fonts.normal, line, (SCREEN_W // 2, 370 + i * 40), TEXT, center=True)
        draw_text(surface, self.fonts.small, "Entrée : retour au menu", (SCREEN_W // 2, SCREEN_H - 50),
                  MUTED, center=True)
