"""Compare full compatibility scans by Python version and rule."""
import argparse
from collections import Counter
import json
from pathlib import Path

from src.compatibility.compatibility_exports import compare_findings, load_snapshot


def _counts(findings):
    return Counter((item["target_version"], item["rule_id"]) for item in findings)


def _delta(before, after, introduced, resolved):
    return {"before": before, "after": after, "delta": after - before,
            "introduced": introduced, "resolved": resolved}


def _comparable(previous, current):
    before_parsers, after_parsers = previous.get("syntax_parsers", {}), current.get("syntax_parsers", {})
    return (previous.get("scope") == current.get("scope") and previous.get("targets") == current.get("targets")
            and isinstance(before_parsers, dict) and isinstance(after_parsers, dict)
            and before_parsers.keys() == after_parsers.keys())


def build_trend(current, past, *, current_number, current_id):
    """Store observed points only. A missing run contributes no point."""
    runs = {number: (run_id, snapshot) for number, run_id, snapshot in past
            if number < current_number and _comparable(snapshot, current)}
    runs[current_number] = current_id, current
    points = []
    for number, (run_id, snapshot) in sorted(runs.items()):
        counts = {target: {} for target in current["targets"]}
        for (target, rule), count in sorted(_counts(snapshot["findings"]).items()):
            counts[target][rule] = count
        points.append({"run_number": number, "run_id": run_id, "commit": (snapshot.get("git") or {}).get("commit"),
                       "counts": counts})
    return {"targets": current["targets"], "runs": points}


def compare_history(current, previous=None, *, baseline_run=None, baseline_unavailable=False):
    result = {"status": "baseline_unavailable" if baseline_unavailable else "initial",
              "current_git": current.get("git"), "baseline_run": baseline_run}
    if previous is None:
        return result

    before_parsers, after_parsers = previous.get("syntax_parsers", {}), current.get("syntax_parsers", {})
    result["baseline_git"] = previous.get("git")
    if not _comparable(previous, current):
        result["status"] = "incompatible"
        return result

    changes = compare_findings(previous["findings"], current["findings"])
    before, after = _counts(previous["findings"]), _counts(current["findings"])
    introduced, resolved = _counts(changes["introduced"]), _counts(changes["resolved"])
    rules = [{"target_version": key[0], "rule_id": key[1],
              **_delta(before[key], after[key], introduced[key], resolved[key])}
             for key in sorted(before.keys() | after.keys())]
    totals = []
    for version in current["targets"]:
        rows = [row for row in rules if row["target_version"] == version]
        sums = [sum(row[key] for row in rows) for key in ("before", "after", "introduced", "resolved")]
        totals.append({"target_version": version, **_delta(*sums)})
    result.update(status="compared", rules=rules, targets=totals,
                  changes={key: changes[key] for key in ("introduced", "resolved")},
                  compiler_changes=[{"target_version": version, "before": before_parsers[version], "after": parser}
                                    for version, parser in sorted(after_parsers.items())
                                    if parser != before_parsers[version]])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current", type=Path)
    baseline = parser.add_mutually_exclusive_group()
    baseline.add_argument("--previous", type=Path)
    baseline.add_argument("--baseline-unavailable", action="store_true")
    parser.add_argument("--baseline-run", type=int)
    parser.add_argument("--prior-run", nargs=3, action="append", default=[], metavar=("NUMBER", "RUN_ID", "SNAPSHOT"))
    parser.add_argument("--current-run", nargs=2, type=int, metavar=("NUMBER", "RUN_ID"))
    parser.add_argument("--trend-out", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.trend_out and (not args.current_run or min(args.current_run) < 1):
        parser.error("--trend-out cần --current-run NUMBER RUN_ID.")
    if args.trend_out and args.trend_out.resolve() in (args.out.resolve(), args.current.resolve()):
        parser.error("Dùng tệp riêng cho báo cáo xu hướng.")
    try:
        current = load_snapshot(args.current)
        previous = None
        unavailable = args.baseline_unavailable
        if args.previous:
            try:
                previous = load_snapshot(args.previous)
            except (OSError, UnicodeError, ValueError):
                unavailable = True
        past = []
        for number, run_id, path in args.prior_run:
            number, run_id = int(number), int(run_id)
            if min(number, run_id) < 1 or (args.current_run and number >= args.current_run[0]):
                continue
            try:
                past.append((number, run_id, load_snapshot(Path(path))))
            except (OSError, UnicodeError, ValueError):
                unavailable = True
        baseline_run = args.baseline_run
        if previous is None and past:
            _, baseline_run, previous = max(past, key=lambda run: run[0])
        report = compare_history(current, previous, baseline_run=baseline_run, baseline_unavailable=unavailable)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.trend_out:
            trend = build_trend(current, past, current_number=args.current_run[0], current_id=args.current_run[1])
            args.trend_out.write_text(json.dumps(trend, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Không đối chiếu được snapshot. {exc}\n")


if __name__ == "__main__":
    main()
