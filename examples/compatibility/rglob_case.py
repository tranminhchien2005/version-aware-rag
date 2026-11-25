"""Compare two uses of Path.rglob on Python 3.11 and 3.12."""

from pathlib import Path
from platform import python_version
from tempfile import TemporaryDirectory


def main():
    print(f"Python {python_version()}")
    with TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "sales.csv").touch()

        ordinary = list(root.rglob("*.csv"))
        print("rglob without keyword:", [path.name for path in ordinary])

        try:
            insensitive = list(root.rglob("*.csv", case_sensitive=False))
        except TypeError as error:
            print(f"rglob with case_sensitive=False: {type(error).__name__}: {error}")
        else:
            print("rglob with case_sensitive=False:", [path.name for path in insensitive])


if __name__ == "__main__":
    main()
