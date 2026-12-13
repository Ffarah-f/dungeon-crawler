class Fireball:
    name = "Boule de feu"
    description = "2 x ATQ + 2 dégats, ignore la défense"
    needs_target = True

    def use(self, hero, arena, target):
        arena.say(f"{hero.name} lance une Boule de feu !")
        arena.bus.publish("special", hero=hero, name="fireball", target=target)
        arena.hit(hero, target, 2 * hero.attack + 2)


class Whirlwind:
    name = "Tourbillon"
    description = "frappe tous les ennemis d'un coup"
    needs_target = False

    def use(self, hero, arena, target=None):
        arena.say(f"{hero.name} tourne sur lui-meme : Tourbillon !")
        arena.bus.publish("special", hero=hero, name="whirlwind", target=None)
        for monster in list(arena.monsters):
            arena.hit(hero, monster, max(1, hero.attack - monster.defense))
