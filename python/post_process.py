"""Post-processing utilities for the ECU validation framework.

This script consumes CAPL generated log files (semicolon separated) and produces
JSON and CSV aggregates as well as simple matplotlib plots. The code is written
as pure Python with optional plotting support (requires matplotlib).
"""

from __future__ import annotations

import csv
import json
import pathlib
import statistics
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, List, Tuple

try:
    import matplotlib.pyplot as plt  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    plt = None


@dataclass
class TestResult:
    timestamp: datetime
    test_name: str
    service_id: int
    expected: str
    actual: str
    status: str

    @classmethod
    def from_row(cls, row: Dict[str, str]) -> "TestResult":
        timestamp = datetime.strptime(row["Timestamp"], "%Y-%m-%d %H:%M:%S")
        service_id = int(row["ServiceId"], 16)
        return cls(
            timestamp=timestamp,
            test_name=row["TestName"],
            service_id=service_id,
            expected=row["Expected"],
            actual=row["Actual"],
            status=row["Status"],
        )


@dataclass
class Summary:
    total: int
    passed: int
    failed: int
    errors: int

    @property
    def pass_rate(self) -> float:
        return (self.passed / self.total * 100.0) if self.total else 0.0


def read_log(path: pathlib.Path) -> Tuple[List[TestResult], Summary]:
    results: List[TestResult] = []
    errors = 0
    with path.open("r", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        for row in reader:
            if row["Timestamp"].startswith("SUMMARY"):
                # summary row contains aggregated data
                parts = {item.split("=")[0]: int(item.split("=")[1]) for item in row.values() if "=" in item}
                summary = Summary(
                    total=parts.get("Pass", 0) + parts.get("Fail", 0) + parts.get("Error", 0),
                    passed=parts.get("Pass", 0),
                    failed=parts.get("Fail", 0),
                    errors=parts.get("Error", 0),
                )
                return results, summary
            if row["Status"] == "":
                errors += 1
                continue
            try:
                results.append(TestResult.from_row(row))
            except Exception:
                errors += 1
    summary = Summary(
        total=len(results),
        passed=sum(1 for r in results if r.status.upper() == "PASS"),
        failed=sum(1 for r in results if r.status.upper() == "FAIL"),
        errors=errors,
    )
    return results, summary


def write_json(results: List[TestResult], summary: Summary, destination: pathlib.Path) -> None:
    payload = {
        "generated_at": datetime.utcnow().isoformat(timespec="seconds"),
        "summary": asdict(summary),
        "results": [
            {
                "timestamp": r.timestamp.isoformat(sep=" "),
                "test_name": r.test_name,
                "service_id": hex(r.service_id),
                "status": r.status,
            }
            for r in results
        ],
    }
    destination.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_csv(summary: Summary, destination: pathlib.Path) -> None:
    with destination.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["metric", "value"])
        writer.writerow(["total", summary.total])
        writer.writerow(["passed", summary.passed])
        writer.writerow(["failed", summary.failed])
        writer.writerow(["errors", summary.errors])
        writer.writerow(["pass_rate", f"{summary.pass_rate:.2f}"])


def plot_results(results: List[TestResult], destination: pathlib.Path) -> None:
    if plt is None:
        print("matplotlib not available, skipping plot generation")
        return
    statuses = [r.status.upper() for r in results]
    counts = {
        "PASS": statuses.count("PASS"),
        "FAIL": statuses.count("FAIL"),
    }
    plt.figure(figsize=(6, 4))
    plt.bar(counts.keys(), counts.values(), color=["#0f9d58", "#db4437"])
    plt.title("UDS Validation Results")
    plt.xlabel("Status")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(destination)
    plt.close()


def compute_response_latency(results: List[TestResult]) -> float:
    if len(results) < 2:
        return 0.0
    deltas = [
        (results[i].timestamp - results[i - 1].timestamp).total_seconds()
        for i in range(1, len(results))
    ]
    return statistics.mean(deltas)


def main() -> None:
    project_root = pathlib.Path(__file__).resolve().parents[1]
    log_path = project_root / "docs" / "logs" / "validation_results.log"
    results, summary = read_log(log_path)

    reports_dir = project_root / "docs" / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    write_json(results, summary, reports_dir / "summary.json")
    write_csv(summary, reports_dir / "summary.csv")
    avg_latency = compute_response_latency(results)
    print(f"Average response latency: {avg_latency:.3f}s over {len(results)} samples")

    plot_results(results, reports_dir / "result_chart.png")


if __name__ == "__main__":
    main()
