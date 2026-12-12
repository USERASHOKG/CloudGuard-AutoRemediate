import argparse
import json
from pathlib import Path
from .scanner import scan


def main() -> None:
    parser = argparse.ArgumentParser(description="CloudGuard AutoRemediate scanner")
    sub = parser.add_subparsers(dest="command", required=True)
    command = sub.add_parser("scan")
    command.add_argument("findings", type=Path)
    command.add_argument("--workdir", type=Path, default=Path(".runtime"))
    command.add_argument("--apply-safe", action="store_true", help="apply only low-risk actions in the local simulation")
    args = parser.parse_args()
    results = scan(args.findings, args.workdir, args.apply_safe)
    print(json.dumps({"findings": len(results), "results": results}, indent=2))
