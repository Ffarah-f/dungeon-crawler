from jeu.conditions import Poisoned
from jeu.factories import GoblinKingFactory, SlimeFactory
from jeu.strategies import Venomous
from conftest import Dice

def setup(arena, monster, strategy, value):
    arena.rng = Dice(value)
    monster.strategy = strategy
    return monster

def test_venomous_poisons(mage_arena):
    slime = setup(mage_arena, SlimeFactory().create_monster(), Venomous(), 0.1)
    slime.act(mage_arena.hero, mage_arena)
    assert isinstance(mage_arena.hero.condition, Poisoned)

def test_crushing_charges_then_hits_double(mage_arena):
    hero = mage_arena.hero
    king = GoblinKingFactory().create_monster()
    king.act(hero, mage_arena)
    king.act(hero, mage_arena)
    assert not king.charging
    king.act(hero, mage_arena)               
    assert king.charging and "défendez-vous" in mage_arena.journal.lines[-1]
    hp = hero.hp
    king.act(hero, mage_arena)
    assert hp - hero.hp == 2 * king.attack and not king.charging
