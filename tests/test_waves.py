from jeu.config import NB_WAVES, WAVES
from jeu.factories import BatFactory, SlimeFactory
from jeu.waves import WaveBuilder, WaveDirector

def test_builder_steps():
    wave = WaveBuilder().start(2).add(SlimeFactory(), 2).add(BatFactory()).describe("Test").build()
    assert wave.number == 2 and wave.description == "Test" and len(wave.monsters) == 3

def test_identical_monsters_are_numbered():
    wave = WaveBuilder().start(1).add(SlimeFactory(), 2).add(BatFactory()).number_duplicates().build()
    assert [m.name for m in wave.monsters] == ["Slime rouge #1", "Slime rouge #2", "Chauve-souris"]

def test_director_follows_the_recipe():
    director = WaveDirector()
    for n in range(1, NB_WAVES + 1):
        assert len(director.build_wave(n).monsters) == len(WAVES[n])
