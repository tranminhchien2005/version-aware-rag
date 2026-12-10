"""Python 3.11 syntax to compare against a Python 3.10 target."""
from typing import TypeVarTuple

Values = TypeVarTuple("Values")


def collect(*values: *Values):
    return values


def read_grid(grid, indices):
    return grid[*indices]


def process(action):
    try:
        action()
    except* ValueError as group:
        print(group)
