import random
from jeu.console import (CombatScreen, Console, MenuScreen)

def make_console(answers):
    answers, printed = list(answers), []
    console = Console(input_fn=lambda prompt="": answers.pop(0), output_fn=printed.append,
                      rng=random.Random(3))
    return console, printed

def start(answers, hero="1"):
    console, printed = make_console(["1", "Aria", hero] + answers)
    console.screen.step()
    console.screen.step()
    return console, printed

def test_create_warrior():
    console, printed = start([], hero="2")
    assert isinstance(console.screen, CombatScreen)
    assert console.screen.arena.hero.title == "Guerrier"

def test_invalid_choice_is_ignored():
    console, printed = make_console(["9"])
    console.screen.step()
    assert "Choix invalide." in printed and isinstance(console.screen, MenuScreen)
