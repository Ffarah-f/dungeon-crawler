import os
import sys
import pytest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jeu.arena import Arena  
from jeu.factories import MageFactory  


class Dice:
    def __init__(self, value=0.9):
        self.value = value

    def random(self):
        return self.value


@pytest.fixture
def dice():
    return Dice()


@pytest.fixture
def mage_arena(dice):
    return Arena("Aria", MageFactory(), rng=dice)
