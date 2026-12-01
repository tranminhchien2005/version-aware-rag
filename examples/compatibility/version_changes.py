"""Input for the static scanner; this file is not executed during a scan."""
import asyncio as aio
import contextlib
import math
import tomllib
from pathlib import Path


def read_config(text):
    return tomllib.loads(text)


async def work():
    async with aio.timeout(5):
        async with aio.TaskGroup() as group:
            group.create_task(aio.sleep(0))


def collect_files():
    with contextlib.chdir("."):
        return list(Path(".").glob("*.py", case_sensitive=False))


def calculate(value):
    return math.cbrt(value), math.exp2(value)
