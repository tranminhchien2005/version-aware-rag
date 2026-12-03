"""Examples of removed APIs and argument forms in Python 3.11 and 3.12."""
import random
import sys

try:
    from importlib.abc import Finder as BaseFinder
except ImportError:
    from importlib.abc import MetaPathFinder as BaseFinder

from pkgutil import ImpImporter


def shuffle_with_callback(items, callback):
    random.shuffle(items, random=callback)


def shuffle_for_target(items):
    if sys.version_info < (3, 11):
        random.shuffle(items, random=random.random)
    else:
        random.shuffle(items)


def pick_items():
    population = {"apple", "pear", "banana"}
    random.seed((1, 2))
    return random.sample(population, 2), random.randrange(10.0)
