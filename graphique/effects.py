import math
import pygame
from .config import BLUE, GOLD, GREEN, RED, TEXT


class Effect:
    duration = 400

    def __init__(self):
        self.start = 0
        self.applied = False

    def progress(self, now):
        return min(1.0, max(0.0, (now - self.start) / self.duration))

    def apply(self, layer):
        pass

    def offset(self, character, now):
        return 0, 0

    def draw(self, surface, sprites, now, pos_of, font):
        pass


def float_text(surface, font, text, color, pos, t):
    img = font.render(text, True, color)
    shadow = font.render(text, True, (20, 10, 12))
    alpha = int(255 * (1 - max(0.0, t - 0.6) / 0.4))
    img.set_alpha(alpha)
    shadow.set_alpha(alpha)
    x, y = pos[0] - img.get_width() // 2, pos[1] - 30 - int(40 * t)
    surface.blit(shadow, (x + 2, y + 2))
    surface.blit(img, (x, y))


class DamageEffect(Effect):
    duration = 450

    def __init__(self, attacker, target, amount, hp_after):
        super().__init__()
        self.attacker, self.target, self.amount, self.hp_after = attacker, target, amount, hp_after

    def apply(self, layer):
        layer.shown_hp[id(self.target)] = self.hp_after

    def offset(self, character, now):
        t = self.progress(now)
        if character is self.attacker and t < 0.5:
            direction = 1 if character.is_hero else -1
            return int(direction * 28 * math.sin(t * 2 * math.pi)), 0
        if character is self.target:
            return int(math.sin(t * 40) * 6 * (1 - t)), 0
        return 0, 0

    def draw(self, surface, sprites, now, pos_of, font):
        pos = pos_of(self.target)
        if pos:
            color = RED if self.target.is_hero else GOLD
            float_text(surface, font, f"-{self.amount}", color, pos, self.progress(now))


class FireballEffect(Effect):
    duration = 380

    def __init__(self, hero, target):
        super().__init__()
        self.hero, self.target = hero, target

    def draw(self, surface, sprites, now, pos_of, font):
        a, b = pos_of(self.hero), pos_of(self.target)
        if not a or not b:
            return
        t = self.progress(now)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - math.sin(t * math.pi) * 40
        for i, alpha in ((1, 120), (2, 60)):
            layer = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.circle(layer, (*BLUE, alpha), (20, 20), 16 - 4 * i)
            surface.blit(layer, (x - 20 - 18 * i, y - 20))
        bolt = sprites.frame("bolt", now, scale=4)
        surface.blit(bolt, (x - bolt.get_width() // 2, y - bolt.get_height() // 2))


class WhirlwindEffect(Effect):
    duration = 420

    def __init__(self, hero):
        super().__init__()
        self.hero = hero

    def draw(self, surface, sprites, now, pos_of, font):
        center = pos_of(self.hero)
        if not center:
            return
        t = self.progress(now)
        angle = 90 - 360 * t
        rect = pygame.Rect(0, 0, 220, 220)
        rect.center = center
        layer = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        pygame.draw.arc(layer, (255, 250, 220, int(220 * (1 - t))), rect,
                        math.radians(angle), math.radians(angle + 140), 10)
        surface.blit(layer, (0, 0))
        sword = pygame.transform.rotate(sprites.icon("sword", 4), angle - 45)
        rad = math.radians(angle)
        x, y = center[0] + math.cos(rad) * 100, center[1] - math.sin(rad) * 100
        surface.blit(sword, (x - sword.get_width() // 2, y - sword.get_height() // 2))


class TextEffect(Effect):

    def __init__(self, character, text, color, icon=None, hp_after=None):
        super().__init__()
        self.character, self.text, self.color, self.icon = character, text, color, icon
        self.hp_after = hp_after

    def apply(self, layer):
        if self.hp_after is not None:
            layer.shown_hp[id(self.character)] = self.hp_after

    def draw(self, surface, sprites, now, pos_of, font):
        pos = pos_of(self.character)
        if not pos:
            return
        t = self.progress(now)
        float_text(surface, font, self.text, self.color, pos, t)
        if self.icon:
            img = sprites.icon(self.icon, 4)
            surface.blit(img, (pos[0] - img.get_width() // 2, pos[1] - img.get_height() // 2))


class EffectsLayer:
    def __init__(self, bus, clock):
        self.clock = clock
        self.effects = []
        self.shown_hp = {}
        self.cursor = 0
        bus.subscribe("damage", self.on_damage)
        bus.subscribe("special", self.on_special)
        bus.subscribe("heal", self.on_heal)
        bus.subscribe("guard", self.on_guard)
        bus.subscribe("miss", self.on_miss)


    def schedule(self, effect, overlap=0):
        now = self.clock()
        effect.start = max(now, self.cursor - overlap)
        self.cursor = effect.start + effect.duration
        self.effects.append(effect)

    def remember(self, character, hp_before):
        self.shown_hp.setdefault(id(character), hp_before)

    def on_damage(self, attacker, target, amount, hp_before):
        self.remember(target, hp_before)
        self.schedule(DamageEffect(attacker, target, amount, target.hp), overlap=150)

    def on_special(self, hero, name, target):
        if name == "fireball" and target is not None:
            self.schedule(FireballEffect(hero, target))
        else:
            self.schedule(WhirlwindEffect(hero))

    def on_heal(self, character, amount):
        self.remember(character, character.hp - amount)
        self.schedule(TextEffect(character, f"+{amount}", GREEN, "potion", hp_after=character.hp))

    def on_guard(self, character):
        self.schedule(TextEffect(character, "Garde !", TEXT, "shield"))

    def on_miss(self, attacker):
        self.schedule(TextEffect(attacker, "raté", TEXT))


    def busy(self):
        return self.clock() < self.cursor

    def hp(self, character):
        return self.shown_hp.get(id(character), character.hp)

    def update(self):
        now = self.clock()
        for effect in self.effects:
            if not effect.applied and now >= effect.start:
                effect.applied = True
                effect.apply(self)
        self.effects = [e for e in self.effects if now < e.start + e.duration]
        if not self.effects:
            self.shown_hp.clear()

    def offset(self, character):
        now = self.clock()
        dx = dy = 0
        for effect in self.effects:
            if effect.start <= now:
                ox, oy = effect.offset(character, now)
                dx, dy = dx + ox, dy + oy
        return dx, dy

    def draw(self, surface, sprites, pos_of, font):
        now = self.clock()
        for effect in self.effects:
            if effect.start <= now:
                effect.draw(surface, sprites, now, pos_of, font)
