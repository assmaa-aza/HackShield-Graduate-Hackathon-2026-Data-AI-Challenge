"""Command line runner."""
import argparse
from pathlib import Path
from .pipeline import process_official_dataset
from .report import write_reports

def main() -> None:
    parser=argparse.ArgumentParser(description="Run VeriClaim on the official synthetic cases")
    parser.add_argument("--output",type=Path,default=Path("results")); args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]; reports=process_official_dataset(root); write_reports(reports,args.output)
    for r in reports: print(f"{r['claim_id']}: {r['decision']['decision']} (fraud={r['decision']['fraud_risk']['band']})")
    print(f"Reports written to {args.output.resolve()}")

if __name__=="__main__": main()
