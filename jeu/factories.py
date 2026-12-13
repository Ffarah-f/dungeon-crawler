from abc import ABC, abstractmethod
from .characters import Hero, Monster
from .specials import Fireball, Whirlwind
from .strategies import Aggressive, Crushing, Erratic, Venomous
from .weapons import Weapon

class HeroFactory(ABC):
    title = "?"
    description = ""

    @abstractmethod
    def create_hero(self, name, bonus_hp=0): ...

class MageFactory(HeroFactory):
    title = "Mage"
    description = "fragile, Boule de feu très puissante"

    def create_hero(self, name, bonus_hp=0):
        return Hero(name, self.title, 32 + bonus_hp, 3, 0,
                    Weapon("Bâton", 2, crit=0.15), Fireball())

class WarriorFactory(HeroFactory):
    title = "Guerrier"
    description = "solide, Tourbillon qui touche tout le monde"

    def create_hero(self, name, bonus_hp=0):
        return Hero(name, self.title, 40 + bonus_hp, 2, 1,
                    Weapon("Épée", 3, crit=0.1), Whirlwind())
    
HERO_FACTORIES = {"mage": MageFactory(), "guerrier": WarriorFactory()}

class MonsterFactory(ABC):
    @abstractmethod
    def create_monster(self): ...

class SlimeFactory(MonsterFactory):
    def create_monster(self):
        return Monster("Slime rouge", 8, 3, 0, xp=5, gold=5, strategy=Aggressive(), kind="slime")

class BatFactory(MonsterFactory):
    def create_monster(self):
        return Monster("Chauve-souris", 6, 3, 0, xp=5, gold=6, strategy=Erratic(), kind="chauve-souris")

class GoblinFactory(MonsterFactory):
    def create_monster(self):
        return Monster("Gobelin", 10, 4, 0, xp=8, gold=10, strategy=Aggressive(), kind="gobelin")

class SkeletonFactory(MonsterFactory):
    def create_monster(self):
        return Monster("Squelette", 14, 5, 1, xp=12, gold=12, strategy=Aggressive(), kind="squelette")

class GoblinKingFactory(MonsterFactory):
    def create_monster(self):
        return Monster("Roi Gobelin", 22, 5, 1, xp=30, gold=30,
                       strategy=Crushing(Aggressive()), can_enrage=True, kind="roi gobelin")

class SlimeKingFactory(MonsterFactory):
    def create_monster(self):
        return Monster("Roi Slime", 55, 6, 1, xp=60, gold=60,
                       strategy=Crushing(Venomous()), boss=True, can_enrage=True, kind="roi slime")

MONSTER_FACTORIES = {
    "slime": SlimeFactory(),
    "chauve-souris": BatFactory(),
    "gobelin": GoblinFactory(),
    "squelette": SkeletonFactory(),
    "roi gobelin": GoblinKingFactory(),
    "roi slime": SlimeKingFactory(),
}