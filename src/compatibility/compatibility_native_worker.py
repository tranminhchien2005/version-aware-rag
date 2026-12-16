"""Internal stdlib-only worker invoked in an isolated Python interpreter."""
import json
from pathlib import Path
import platform
import sys


def compile_error(source):
    try:
        compile(source, "<source>", "exec", dont_inherit=True)
    except SyntaxError as exc:
        return {"message": exc.msg, "line": exc.lineno, "column": exc.offset,
                "end_line": exc.end_lineno, "end_column": exc.end_offset}
    return None


def main():
    action, *targets = sys.argv[1:]
    if action == "version":
        print(json.dumps(platform.python_version()))
        return
    source = sys.stdin.buffer.read().decode("utf-8")
    if action == "check":
        result = compile_error(source)
    elif action == "scan":
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
        from src.compatibility.scanner import scan_compatibility_targets

        result = {version: [item.to_dict() for item in rows]
                  for version, rows in scan_compatibility_targets(source, targets).items()}
    else:
        raise ValueError("Invalid worker operation.")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
