NB_WAVES = 8               # vague 4 : Roi Gobelin, vague 8 : Roi Slime (boss final)
POTION_HEAL = 12
REST_HEAL_PERCENT = 30     # PV rendus entre deux vagues (bonus)
SPECIAL_COOLDOWN = 3       

WAVES = {
    1: ["slime", "slime"],
    2: ["slime", "chauve-souris"],
    3: ["gobelin", "chauve-souris"],
    4: ["roi gobelin", "gobelin", "gobelin"],
    5: ["squelette", "slime"],
    6: ["squelette", "gobelin", "chauve-souris"],
    7: ["squelette", "squelette"],
    8: ["roi slime"],
}

DIFFICULTIES = {
    "facile": {"hp": 8, "gold": 20, "monster_atk": 0},
    "normal": {"hp": 0, "gold": 15, "monster_atk": 0},
    "difficile": {"hp": 0, "gold": 10, "monster_atk": 1},
}

SHOP = [
    ("potion", "Potion de soin (+12 PV)", 10),
    ("feu", "Enchantement de feu (+2 dégâts)", 30),
    ("affute", "Affutage (+15 % de coup critique)", 20),
    ("givre", "Enchantement de givre (25 % d'étourdir)", 25),
    ("armure", "Pièce d'armure (+1 défense)", 25),
]
