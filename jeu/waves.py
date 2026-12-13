from collections import Counter
from .config import WAVES
from .factories import MONSTER_FACTORIES

class Wave:
    def __init__(self, number, monsters, description):
        self.number = number
        self.monsters = monsters
        self.description = description
    @property
    def alive(self):
        return [m for m in self.monsters if m.alive]
    @property
    def cleared(self):
        return not self.alive

class WaveBuilder:
    def __init__(self):
        self.reset()

    def reset(self):
        self._number, self._monsters, self._description = 1, [], ""
        return self

    def start(self, number):
        self.reset()
        self._number = number
        return self

    def add(self, factory, count=1):
        for _ in range(count):
            self._monsters.append(factory.create_monster())
        return self

    def describe(self, text):
        self._description = text
        return self

    def number_duplicates(self):
        counts = Counter(m.name for m in self._monsters)
        seen = Counter()
        for m in self._monsters:
            if counts[m.name] > 1:
                seen[m.name] += 1
                m.name = f"{m.name} #{seen[m.name]}"
        return self

    def build(self):
        return Wave(self._number, self._monsters, self._description)

class WaveDirector:
    def __init__(self, builder=None):
        self.builder = builder or WaveBuilder()

    def build_wave(self, number):
        names = WAVES[number]
        b = self.builder.start(number)
        for name in names:
            b.add(MONSTER_FACTORIES[name])
        if "roi slime" in names:
            text = "Le sol tremble... le ROI SLIME arrive !"
        elif "roi gobelin" in names:
            text = "Les trompettes sonnent : le Roi Gobelin et sa horde !"
        else:
            text = None
        if text is None:
            counts = Counter(m.name for m in b._monsters)
            text = "Les portes s'ouvrent : " + ", ".join(
                f"{name} x{n}" if n > 1 else name for name, n in counts.items()) + "."
        return b.describe(text).number_duplicates().build()