import random
from .config import DIFFICULTIES, NB_WAVES, REST_HEAL_PERCENT, SHOP
from .conditions import Normal
from .events import EventBus, Journal, Purse, ScoreTracker
from .waves import WaveDirector
from .weapons import ENCHANTMENTS


class Arena:
    def __init__(self, name, hero_factory, difficulty="normal", rng=None, director=None):
        self.rng = rng or random.Random()
        self.bus = EventBus()
        self.journal = Journal(self.bus)
        self.scores = ScoreTracker(self.bus)
        settings = DIFFICULTIES[difficulty]
        self.monster_atk = settings["monster_atk"]
        self.hero = hero_factory.create_hero(name, bonus_hp=settings["hp"])
        self.hero.gold = settings["gold"]
        self.purse = Purse(self.bus, self.hero)
        self.director = director or WaveDirector()
        self.history = []
        self.turn = 0
        self.phase = "combat"      
        self.wave = None
        self.start_wave(1)


    def say(self, text):
        self.bus.publish("message", text=text)

    @property
    def monsters(self):
        return self.wave.alive

    def target(self, index):
        alive = self.monsters
        return alive[index] if 0 <= index < len(alive) else None

    @property
    def finished(self):
        return self.phase in ("won", "lost")


    def hit(self, attacker, target, damage):
        hp_before = target.hp
        target.take_damage(damage)
        self.bus.publish("damage", attacker=attacker, target=target, amount=damage, hp_before=hp_before)
        self.say(f"{attacker.name} inflige {damage} dégats à {target.name} ({target.hp_text()})")
        if not target.alive:
            if target.is_hero:
                self.say(f"{target.name} est mort...")
            else:
                self.say(f"{target.name} est vaincu !")
            self.bus.publish("death", character=target)

    def monster_hits(self, monster, hero, multiplier=1, bonus=0):
        damage = max(1, (monster.attack + bonus) * multiplier - hero.defense)
        if hero.guarding:
            damage = max(1, damage // 2)
        self.hit(monster, hero, damage)


    def play(self, command):
        # False si l'action est impossible (pas de potion...) -> les monstres ne jouent pas
        if self.phase != "combat":
            return False
        hero = self.hero
        can_act, message = hero.condition.start_turn(hero)
        if message:
            self.say(message)
        if not hero.alive:
            self.phase = "lost"
            return True
        if can_act:
            if not command.execute(self):
                return False
            self.history.append(command)
        self.turn += 1
        self.monsters_turn()
        hero.guarding = False
        hero.cooldown = max(0, hero.cooldown - 1)
        self.check_end_of_turn()
        return True

    def monsters_turn(self):
        for monster in self.monsters:
            if not self.hero.alive:
                break
            can_act, message = monster.condition.start_turn(monster)
            if message:
                self.say(message)
            if can_act and monster.alive:
                monster.act(self.hero, self)

    def check_end_of_turn(self):
        if not self.hero.alive:
            self.phase = "lost"
        elif self.wave.cleared:
            self.wave_cleared()


    def start_wave(self, number):
        self.wave = self.director.build_wave(number)
        for monster in self.wave.monsters:
            monster.base_attack += self.monster_atk
        self.phase = "combat"
        self.say(f"=== Vague {number}/{NB_WAVES} ===")
        self.say(self.wave.description)

    def wave_cleared(self):
        number = self.wave.number
        self.bus.publish("wave_cleared", number=number)
        if number == NB_WAVES:
            self.phase = "won"
            self.say("Le Roi Slime est vaincu : vous avez fini le donjon !")
            return
        hero = self.hero
        hero.condition = Normal()
        hero.cooldown = 0
        gained = hero.heal(hero.max_hp * REST_HEAL_PERCENT // 100)
        self.say(f"Vague {number} terminée ! Vous reprenez votre souffle : +{gained} PV.")
        self.phase = "shop"

    def buy(self, key):
        items = {k: (label, price) for k, label, price in SHOP}
        label, price = items[key]
        hero = self.hero
        if hero.gold < price:
            self.say(f"Pas assez d'or pour {label} ({price} or, vous avez {hero.gold}).")
            return False
        hero.gold -= price
        if key == "potion":
            hero.potions += 1
        elif key == "armure":
            hero.defense += 1
        else:
            hero.weapon = ENCHANTMENTS[key](hero.weapon)
        self.say(f"Achete : {label}. Il vous reste {hero.gold} or.")
        return True

    def next_wave(self):
        if self.phase == "shop":
            self.start_wave(self.wave.number + 1)
