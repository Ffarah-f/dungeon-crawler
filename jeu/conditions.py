from abc import ABC, abstractmethod

class Condition(ABC):
    name = "?"

    @abstractmethod
    def start_turn(self, character): ...

    def __str__(self):
        return self.name

class Normal(Condition):
    name = "normal"

    def start_turn(self, character):
        return True, None

class Poisoned(Condition):
    name = "empoisonné"

    def __init__(self, turns=3, damage=2):
        self.turns = turns
        self.damage = damage

    def __str__(self):
        return f"{self.name} ({self.turns} tours)"

    def start_turn(self, character):
        character.take_damage(self.damage)
        self.turns -= 1
        if self.turns <= 0:
            character.condition = Normal()
        return True, f"{character.name} souffre du poison : -{self.damage} PV"

class Stunned(Condition):
    name = "étourdi"

    def start_turn(self, character):
        character.condition = Normal()
        return False, f"{character.name} est étourdi et passe son tour"
