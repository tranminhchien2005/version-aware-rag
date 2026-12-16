"""Validate and select data from the compatibility trend artifact."""
import json

from .compatibility_rules import TARGETS


def validate_trend(report):
    if not isinstance(report, dict) or not isinstance(report.get("targets"), list) or not isinstance(report.get("runs"), list):
        raise ValueError("Cần tệp compatibility-trend.json từ một lượt quét toàn repo.")
    targets, runs = report["targets"], report["runs"]
    if not targets or targets != [target for target in TARGETS if target in targets] or not runs:
        raise ValueError("Báo cáo thiếu phiên bản Python hoặc lượt quét.")
    previous = 0
    for run in runs:
        if not isinstance(run, dict):
            raise ValueError("Báo cáo chứa lượt quét sai định dạng.")
        number, run_id, counts = run.get("run_number"), run.get("run_id"), run.get("counts")
        if (type(number) is not int or number <= previous or type(run_id) is not int or run_id < 1
                or not isinstance(counts, dict) or set(counts) != set(targets)):
            raise ValueError("Báo cáo chứa lượt quét hoặc thứ tự không hợp lệ.")
        for rules in counts.values():
            if not isinstance(rules, dict) or any(not rule or type(count) is not int or count < 0
                                                   for rule, count in rules.items()):
                raise ValueError("Báo cáo chứa số cảnh báo sai định dạng.")
        previous = number
    return report


def load_trend(data):
    return validate_trend(json.loads(data))


def warning_count(run, target, rule=None):
    counts = run["counts"][target]
    return counts.get(rule, 0) if rule is not None else sum(counts.values())
