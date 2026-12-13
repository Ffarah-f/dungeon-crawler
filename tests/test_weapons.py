from jeu.conditions import Stunned
from jeu.factories import SlimeFactory
from jeu.weapons import FireEnchantment, FrostEnchantment, Weapon
from conftest import Dice

def test_fire_adds_damage_and_stacks():
    staff = Weapon("Bâton", 2)
    weapon = FireEnchantment(FireEnchantment(staff))
    assert weapon.damage == 6 and weapon.name == "Bâton de feu de feu"
    assert staff.damage == 2   # l'arme d'origine n'est pas modifiée

def test_frost_can_stun():
    slime = SlimeFactory().create_monster()
    weapon = FrostEnchantment(Weapon("Bâton", 2))
    assert weapon.on_hit(slime, Dice(0.9)) is None
    assert "gèle" in weapon.on_hit(slime, Dice(0.1)) and isinstance(slime.condition, Stunned)

def test_buying_enchantment_wraps_hero_weapon(mage_arena):
    mage_arena.hero.gold = 100
    before = mage_arena.hero.attack
    assert mage_arena.buy("feu")
    assert isinstance(mage_arena.hero.weapon, FireEnchantment)
    assert mage_arena.hero.attack == before + 2
