class Weapon:
    def __init__(self, name, damage, crit=0.1):
        self._name, self._damage, self._crit = name, damage, crit

    @property
    def name(self):
        return self._name

    @property
    def damage(self):
        return self._damage

    @property
    def crit(self):
        return self._crit

    def on_hit(self, target, rng):
        return None

    def __str__(self):
        return f"{self.name} ({self.damage} dégats, {self.crit:.0%} critique)"

class Enchantment(Weapon):
    suffix = ""

    def __init__(self, inner):
        self._inner = inner

    @property
    def name(self):
        return f"{self._inner.name} {self.suffix}"

    @property
    def damage(self):
        return self._inner.damage

    @property
    def crit(self):
        return self._inner.crit

    def on_hit(self, target, rng):
        return self._inner.on_hit(target, rng)

class FireEnchantment(Enchantment):
    suffix = "de feu"

    @property
    def damage(self):
        return self._inner.damage + 2

class SharpEnchantment(Enchantment):
    suffix = "affûté"

    @property
    def crit(self):
        return min(0.75, self._inner.crit + 0.15)

class FrostEnchantment(Enchantment):
    suffix = "de givre"

    def on_hit(self, target, rng):
        from .conditions import Stunned

        message = self._inner.on_hit(target, rng)
        if message is None and target.alive and rng.random() < 0.25:
            target.condition = Stunned()
            return f"Le givre gèle {target.name} : il passera son prochain tour !"
        return message

ENCHANTMENTS = {"feu": FireEnchantment, "affute": SharpEnchantment, "givre": FrostEnchantment}
