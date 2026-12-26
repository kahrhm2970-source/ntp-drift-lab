#!/usr/bin/env python3
"""Offline NTP clock-drift checker for network and CCTV devices.

Reads a CSV export with device, checked_at, and offset_seconds columns and
classifies each device by the largest absolute clock offset observed.
No network access is performed.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def classify(max_abs_offset: float) -> str:
    if max_abs_offset <= 1:
        return "ok"
    if max_abs_offset <= 5:
        return "warning"
    return "critical"


def analyze(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    offsets: dict[str, list[float]] = defaultdict(list)
    for line, row in enumerate(rows, start=2):
        device = (row.get("device") or "").strip()
        raw_offset = (row.get("offset_seconds") or "").strip()
        if not device or not raw_offset:
            raise ValueError(f"Missing device or offset_seconds on CSV line {line}")
        try:
            offsets[device].append(float(raw_offset))
        except ValueError as exc:
            raise ValueError(f"Invalid offset_seconds on CSV line {line}: {raw_offset}") from exc

    report = []
    for device in sorted(offsets):
        values = offsets[device]
        max_abs = max(abs(value) for value in values)
        report.append(
            {
                "device": device,
                "checks": len(values),
                "latest_offset_seconds": values[-1],
                "max_abs_offset_seconds": max_abs,
                "status": classify(max_abs),
            }
        )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Classify NTP clock drift from a CSV export.")
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--json", action="store_true", help="Print JSON instead of a text table")
    args = parser.parse_args()

    with args.csv_file.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    report = analyze(rows)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for item in report:
            print(
                f"{item['device']}: {item['status']} "
                f"(checks={item['checks']}, latest={item['latest_offset_seconds']}s, "
                f"max_abs={item['max_abs_offset_seconds']}s)"
            )
    return 1 if any(item["status"] == "critical" for item in report) else 0


if __name__ == "__main__":
    raise SystemExit(main())
