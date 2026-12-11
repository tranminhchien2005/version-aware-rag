"""Emit GitHub Checks warnings for new compatibility findings in a PR."""
import argparse
from collections import defaultdict
import json
from pathlib import Path, PurePosixPath
from urllib.parse import unquote


def _escaped(value, *, property=False):
    text = value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return text.replace(":", "%3A").replace(",", "%2C") if property else text


def annotations(report):
    groups = defaultdict(dict)
    for run in report["runs"]:
        version = run["automationDetails"]["id"].split("/")[1]
        for result in run["results"]:
            if result.get("baselineState") != "new":
                continue
            location = result["locations"][0]["physicalLocation"]
            path = unquote(location["artifactLocation"]["uri"])
            relative = PurePosixPath(path)
            if (relative.is_absolute() or relative.as_posix() != path or ".." in relative.parts
                    or relative.suffix.lower() != ".py" or ".zip!/" in path.lower()
                    or any(char == "\\" or ord(char) < 32 for char in path)):
                continue
            region = location["region"]
            line, column = region["startLine"], region.get("startColumn", 1)
            if type(line) is not int or type(column) is not int or min(line, column) < 1:
                continue
            groups[path, line, column, result["ruleId"]][version] = result["message"]["text"]

    for (path, line, column, rule), messages in sorted(groups.items()):
        versions = ", ".join(sorted(messages))
        title = _escaped(f"{rule} · Python {versions}", property=True)
        message = _escaped("\n".join(dict.fromkeys(messages.values())))
        yield f"::warning file={_escaped(path, property=True)},line={line},col={column},title={title}::{message}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sarif", type=Path)
    args = parser.parse_args()
    try:
        report = json.loads(args.sarif.read_text(encoding="utf-8-sig"))
        commands = list(annotations(report))
    except (OSError, UnicodeError, ValueError, TypeError, KeyError, IndexError, AttributeError):
        parser.exit(2, "Chưa đọc được vị trí cảnh báo từ SARIF.\n")
    for command in commands[:10]:
        print(command)
    if len(commands) > 10:
        print(f"Đã gắn 10/{len(commands)} vị trí. Xem đầy đủ trong Summary và SARIF.")


if __name__ == "__main__":
    main()
