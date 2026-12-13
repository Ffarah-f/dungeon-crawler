import os
import random
import pytest
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
pygame = pytest.importorskip("pygame")
from jeu.arena import Arena  
from jeu.commands import AttackCommand  
from jeu.factories import MageFactory  
from graphique.app import App  
from graphique.effects import DamageEffect, EffectsLayer  
from graphique.screens import (CombatScreen, EndScreen, HeroSelectScreen, MenuScreen,  SettingsScreen, ShopScreen)


def key(k, text=""):
    return pygame.event.Event(pygame.KEYDOWN, key=k, unicode=text)


@pytest.fixture
def app():
    return App(rng=random.Random(1))


def test_keys_play_the_same_commands_as_the_terminal(app):
    arena = Arena("Aria", MageFactory(), rng=random.Random(1))
    app.change(CombatScreen(app, arena))
    app.step([key(pygame.K_RIGHT), key(pygame.K_1)])      # cible 2, attaque
    assert arena.turn == 1 and arena.wave.monsters[1].hp < arena.wave.monsters[1].max_hp
    assert isinstance(arena.history[0], AttackCommand) and arena.history[0].target_index == 1


def test_effects_layer_listens_to_the_bus(dice):
    now = [0]
    arena = Arena("Aria", MageFactory(), rng=dice)       # pas de coup critique
    layer = EffectsLayer(arena.bus, lambda: now[0])
    slime = arena.wave.monsters[0]
    arena.play(AttackCommand(0))
    kinds = [type(e) for e in layer.effects]
    assert kinds[0] is DamageEffect and len(kinds) == 3        # le coup du héros + 2 slimes
    assert layer.hp(slime) == slime.max_hp                     # la barre n'a pas encore bougé
    layer.update()
    assert layer.hp(slime) == slime.hp                         # elle bouge quand l'effet démarre
    assert layer.busy()
    now[0] = 10_000
    layer.update()
    assert not layer.busy() and layer.effects == []


def test_every_screen_draws(app):
    arena = Arena("Aria", MageFactory(), rng=random.Random(1))
    for screen in (MenuScreen(app), SettingsScreen(app), HeroSelectScreen(app), CombatScreen(app, arena),
                   ShopScreen(app, arena), EndScreen(app, arena)):
        app.change(screen)
        app.step([])
