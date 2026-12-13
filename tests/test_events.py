from jeu.conditions import Normal, Poisoned
from jeu.events import EventBus
from jeu.factories import SlimeFactory

def test_bus_subscribe_publish_unsubscribe():
    bus, got = EventBus(), []
    bus.subscribe("x", lambda value: got.append(value))
    bus.publish("x", value=1)
    bus.unsubscribe("x", got.append)   # la lambda reste abonnée
    assert got == [1]


def test_purse_gives_gold_on_kill(mage_arena):
    gold = mage_arena.hero.gold
    mage_arena.bus.publish("death", character=mage_arena.wave.monsters[0])
    assert mage_arena.hero.gold == gold + 5 and "  +5 or" in mage_arena.journal.lines

def test_poison_wears_off():
    slime = SlimeFactory().create_monster()
    slime.condition = Poisoned(turns=2, damage=2)
    slime.condition.start_turn(slime)
    slime.condition.start_turn(slime)
    assert slime.hp == 4 and isinstance(slime.condition, Normal)
