"""Command line runner."""
import argparse
from pathlib import Path

from .metrics import compute_metrics, write_results
from .pipeline import process_official_dataset
from .report import write_reports


def main() -> None:
    parser = argparse.ArgumentParser(description="Run VeriClaim on the official synthetic cases")
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    reports = process_official_dataset(root)
    write_reports(reports, args.output)
    for r in reports:
        print(f"{r['claim_id']}: {r['decision']['decision']} (fraud={r['decision']['fraud_risk']['band']})")
    m = compute_metrics(reports)
    write_results(m, root / "RESULTS.md", args.output)
    acc = "n/a" if m["decision_accuracy"] is None else f"{m['decision_accuracy']:.0%}"
    print(f"Accuracy={acc} | review_rate={m['human_review_rate']:.0%} | avg_ms={m['avg_ms']}")
    print(f"Reports written to {args.output.resolve()}")


if __name__ == "__main__":
    main()