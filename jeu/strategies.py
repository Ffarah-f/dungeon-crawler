from abc import ABC, abstractmethod
from .conditions import Poisoned

class MonsterStrategy(ABC):
    description = ""

    @abstractmethod
    def act(self, monster, hero, arena): ...

class Aggressive(MonsterStrategy):
    description = "attaque à chaque tour"

    def act(self, monster, hero, arena):
        arena.monster_hits(monster, hero)

class Venomous(MonsterStrategy):
    description = "attaque, 30 % de chances d'empoisonner"

    def act(self, monster, hero, arena):
        arena.monster_hits(monster, hero)
        if hero.alive and not isinstance(hero.condition, Poisoned) and arena.rng.random() < 0.3:
            hero.condition = Poisoned()
            arena.say(f"  {hero.name} est empoisonné !")

class Erratic(MonsterStrategy):
    description = "rate souvent, mais frappe plus fort quand il touche"

    def act(self, monster, hero, arena):
        if arena.rng.random() < 0.4:
            arena.say(f"{monster.name} vole dans tous les sens et rate son attaque.")
            arena.bus.publish("miss", attacker=monster)
        else:
            arena.monster_hits(monster, hero, bonus=1)

class Crushing(MonsterStrategy):
    #tous les 3 tours il prépare, puis frappe x2 le tour suivant
    description = "prépare un coup écrasant (x2) tous les 3 tours"
    def __init__(self, inner=None):
        self.inner = inner or Aggressive()
        self.turns = 0

    def act(self, monster, hero, arena):
        if monster.charging:
            monster.charging = False
            arena.say(f"{monster.name} abat un COUP ÉCRASANT !")
            arena.monster_hits(monster, hero, multiplier=2)
            return
        self.turns += 1
        if self.turns % 3 == 0:
            monster.charging = True
            arena.say(f"{monster.name} lwve son arme... (conseil : défendez-vous !)")
        else:
            self.inner.act(monster, hero, arena)