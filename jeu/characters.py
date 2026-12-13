from .conditions import Normal


class Character:
    is_hero = False

    def __init__(self, name, max_hp, attack, defense):
        self.name = name
        self.max_hp = max_hp
        self.base_attack = attack
        self.defense = defense
        self.hp = max_hp
        self.condition = Normal()

    @property
    def attack(self):
        return self.base_attack

    @property
    def alive(self):
        return self.hp > 0

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def heal(self, amount):
        before = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - before

    def hp_text(self):
        return f"PV {self.hp}/{self.max_hp}" if self.alive else "K.O"

    def hp_bar(self, width=10):
        filled = round(width * self.hp / self.max_hp) if self.max_hp else 0
        return "[" + "#" * filled + "-" * (width - filled) + "]"

    def __str__(self):
        return f"{self.name} - {self.hp_text()}"

class Hero(Character):
    is_hero = True

    def __init__(self, name, title, max_hp, attack, defense, weapon, special):
        super().__init__(name, max_hp, attack, defense)
        self.title = title
        self.weapon = weapon
        self.special = special
        self.gold = 0
        self.potions = 1
        self.cooldown = 0
        self.guarding = False

    @property
    def attack(self):
        return self.base_attack + self.weapon.damage

    @property
    def special_ready(self):
        return self.cooldown == 0

    def __str__(self):
        return f"{self.name} le {self.title.lower()} - {self.hp_text()}"

class Monster(Character):
    def __init__(self, name, max_hp, attack, defense, xp, gold, strategy,
                 boss=False, can_enrage=False, kind=None):
        super().__init__(name, max_hp, attack, defense)
        self.kind = kind or name.lower()
        self.xp = xp
        self.gold = gold
        self.strategy = strategy
        self.boss = boss
        self.can_enrage = can_enrage
        self.charging = False

    @property
    def enraged(self):
        return self.can_enrage and self.alive and self.hp <= self.max_hp // 2

    @property
    def attack(self):
        return self.base_attack + (2 if self.enraged else 0)

    def act(self, hero, arena):
        self.strategy.act(self, hero, arena)

    def __str__(self):
        text = super().__str__()
        if self.enraged:
            text += " (EN RAGE)"
        if self.charging:
            text += " (prepare un coup !)"
        return text
