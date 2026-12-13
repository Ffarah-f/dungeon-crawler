from jeu.commands import AttackCommand
from jeu.conditions import Stunned
from jeu.config import NB_WAVES

def clear_wave(arena):
    for m in arena.wave.monsters:
        m.hp = 1
    while arena.phase == "combat":
        arena.play(AttackCommand(0))

def test_cleared_wave_gives_gold_rest_and_shop(mage_arena):
    hero = mage_arena.hero
    starting_gold = hero.gold
    hero.hp = 10
    clear_wave(mage_arena)
    assert mage_arena.phase == "shop" and hero.gold == starting_gold + 2 * 5
    assert hero.hp > 10 and mage_arena.scores.kills == 2

def test_beat_all_waves_wins(mage_arena):
    for n in range(1, NB_WAVES + 1):
        assert mage_arena.wave.number == n
        clear_wave(mage_arena)
        mage_arena.next_wave()
    assert mage_arena.phase == "won" and mage_arena.finished

def test_death_is_defeat(mage_arena):
    mage_arena.hero.hp = 1
    mage_arena.play(AttackCommand(0))
    assert mage_arena.phase == "lost" and "Aria est mort..." in mage_arena.journal.lines

def test_stunned_hero_loses_turn(mage_arena):
    mage_arena.hero.condition = Stunned()
    mage_arena.play(AttackCommand(0))
    assert mage_arena.wave.monsters[0].hp == 8
    assert "Aria est étourdi et passe son tour" in mage_arena.journal.lines
