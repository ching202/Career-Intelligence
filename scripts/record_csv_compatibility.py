"""Save reproducible synthetic CSV inputs and observed loader outcomes."""

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from career_intelligence.data import DataValidationError, REQUIRED_COLUMNS, load_csv


def record(output):
    output.mkdir(parents=True, exist_ok=False)
    rows = [dict(zip(REQUIRED_COLUMNS, values)) for values in [
        ["CSV-1", 'Developer, "Platform"', "Café 東京", "Seattle, WA", "Remote", "Entry",
         "80000", "100000", "USD", "annual", "Python;SQL", "2026-12-02", "Synthetic Week 10 fixture"],
        ["CSV-2", "Backend\nDeveloper", "Example Research", "Seattle, WA", "Hybrid", "Mid",
         "", "", "USD", "annual", "Java;SQL", "", "Synthetic Week 10 fixture"],
    ]]
    inputs = {}
    for label, ending in [("lf", "\n"), ("crlf", "\r\n"), ("cr", "\r")]:
        stream = StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=REQUIRED_COLUMNS, lineterminator=ending, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(rows)
        inputs[label] = stream.getvalue().encode("utf-8")
    inputs["malformed"] = inputs["lf"] + b'"unterminated'
    cases = []
    for name, raw in inputs.items():
        (output / (name + ".csv")).write_bytes(raw)
        case = {"input": name + ".csv", "sha256": hashlib.sha256(raw).hexdigest(),
                "expected": "rejected" if name == "malformed" else "accepted"}
        try:
            result = load_csv(raw)
            case.update(outcome="accepted", jobs=len(result.jobs), titles=result.jobs.title.tolist(),
                        median_salary=float(result.jobs.salary_mid_usd.median()),
                        salary_coverage=100 * result.jobs.salary_mid_usd.notna().mean(),
                        source_records=result.jobs.source_row.tolist())
        except DataValidationError as exc:
            case.update(outcome="rejected", error=str(exc))
        case["matched_expectation"] = case["expected"] == case["outcome"]
        if case["outcome"] == "accepted":
            case["matched_expectation"] &= (case["jobs"] == 2 and case["median_salary"] == 90000
                and case["salary_coverage"] == 50 and case["titles"] == [row["title"] for row in rows])
        cases.append(case)
    report = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(),
              "execution": "AI-assisted programmatic verification; not browser checks or student hours",
              "loader_sha256": hashlib.sha256((ROOT / "career_intelligence/data.py").read_bytes()).hexdigest(),
              "cases": cases}
    (output / "results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return int(not all(case["matched_expectation"] for case in cases))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    raise SystemExit(record(parser.parse_args().output.resolve()))
