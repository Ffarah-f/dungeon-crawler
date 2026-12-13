from jeu.commands import AttackCommand, DefendCommand, PotionCommand, SpecialCommand

def test_attack_shows_remaining_hp(mage_arena):
    assert mage_arena.play(AttackCommand(0))
    assert "Aria inflige 5 dégats à Slime rouge #1 (PV 3/8)" in mage_arena.journal.lines
    assert "Slime rouge #1 inflige 3 dégats à Aria (PV 29/32)" in mage_arena.journal.lines

def test_killing_blow_shows_ko(mage_arena):
    mage_arena.wave.monsters[0].hp = 2
    mage_arena.play(AttackCommand(0))
    assert "Aria inflige 5 dégats à Slime rouge #1 (K.O)" in mage_arena.journal.lines
    assert str(mage_arena.wave.monsters[0]) == "Slime rouge #1 - K.O"

def test_fireball_then_cooldown(mage_arena):
    mage_arena.play(SpecialCommand(0))
    assert not mage_arena.wave.monsters[0].alive
    assert mage_arena.hero.cooldown == 3
    assert not mage_arena.play(SpecialCommand(0))

def test_potion(mage_arena):
    hero = mage_arena.hero
    assert not mage_arena.play(PotionCommand())     #max pv
    hero.hp = 10
    assert mage_arena.play(PotionCommand())
    assert hero.potions == 0 and hero.hp == 22 - 6  
    assert not mage_arena.play(PotionCommand())

def test_defend_halves_damage(mage_arena):
    mage_arena.play(DefendCommand())
    assert mage_arena.hero.hp == mage_arena.hero.max_hp - 2   
    assert not mage_arena.hero.guarding
