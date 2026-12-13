from abc import ABC, abstractmethod
from .config import POTION_HEAL, SPECIAL_COOLDOWN

class Command(ABC):
    label = "?"

    @abstractmethod
    def execute(self, arena): ...

class AttackCommand(Command):
    label = "Attaquer"

    def __init__(self, target_index=0):
        self.target_index = target_index

    def execute(self, arena):
        target = arena.target(self.target_index)
        if target is None:
            arena.say("Cible invalide.")
            return False
        hero = arena.hero
        damage = max(1, hero.attack - target.defense)
        if arena.rng.random() < hero.weapon.crit:
            damage *= 2
            arena.say("Coup critique !")
        arena.hit(hero, target, damage)
        message = hero.weapon.on_hit(target, arena.rng)
        if message:
            arena.say(message)
        return True

class SpecialCommand(Command):
    label = "Capacité speciale"

    def __init__(self, target_index=0):
        self.target_index = target_index

    def execute(self, arena):
        hero = arena.hero
        if not hero.special_ready:
            arena.say(f"{hero.special.name} n'est pas prete (encore {hero.cooldown} tour(s)).")
            return False
        target = arena.target(self.target_index) if hero.special.needs_target else None
        if hero.special.needs_target and target is None:
            arena.say("Cible invalide.")
            return False
        hero.special.use(hero, arena, target)
        hero.cooldown = SPECIAL_COOLDOWN + 1
        return True

class PotionCommand(Command):
    label = "Boire une potion"

    def execute(self, arena):
        hero = arena.hero
        if hero.potions == 0:
            arena.say("Vous n'avez plus de potion.")
            return False
        if hero.hp == hero.max_hp:
            arena.say("Vos PV sont déja au maximum.")
            return False
        hero.potions -= 1
        gained = hero.heal(POTION_HEAL)
        arena.say(f"{hero.name} boit une potion : +{gained} PV ({hero.hp_text()})")
        arena.bus.publish("heal", character=hero, amount=gained)
        return True

class DefendCommand(Command):
    label = "Se défendre"

    def execute(self, arena):
        arena.hero.guarding = True
        arena.bus.publish("guard", character=arena.hero)
        arena.say(f"{arena.hero.name} leve sa garde : dégats recus divisés par 2 ce tour.")
        return True
