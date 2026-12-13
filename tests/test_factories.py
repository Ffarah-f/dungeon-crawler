from jeu.factories import (MONSTER_FACTORIES, MageFactory, MonsterFactory, WarriorFactory)
from jeu.specials import Fireball, Whirlwind

def test_mage_and_warrior_are_different():
    mage, warrior = MageFactory().create_hero("A"), WarriorFactory().create_hero("B")
    assert mage.title == "Mage" and isinstance(mage.special, Fireball)
    assert warrior.title == "Guerrier" and isinstance(warrior.special, Whirlwind)
    assert warrior.max_hp > mage.max_hp and warrior.defense > mage.defense

def test_every_monster_factory_creates_a_new_monster():
    for factory in MONSTER_FACTORIES.values():
        assert isinstance(factory, MonsterFactory)
        a, b = factory.create_monster(), factory.create_monster()
        assert a is not b and a.alive
