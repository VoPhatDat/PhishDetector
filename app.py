import argparse
from pathlib import Path

from api.rest_api import create_app
from utils.scanner import scan_paths
from utils.summary import build_scan_summary


def _print_terminal_results(results: list[dict]) -> None:
    for index, item in enumerate(results, start=1):
        print(
            f"[{index:<2}] "
            f"{Path(item['path']).name:<35} | "
            f"Risk: {item['risk_score']:>3}/100 | "
            f"Level: {item['level']:<8} | "
            f"Sender: {item.get('sender') or 'N/A'}"
        )

    summary = build_scan_summary(results)
    print("\n=== Final Summary ===")
    print(f"Total files: {summary['total_files']}")
    print(f"Low: {summary['low']}")
    print(f"Medium: {summary['medium']}")
    print(f"High: {summary['high']}")
    print(f"Average risk: {summary['average_risk']}")
    print(f"Max risk: {summary['max_risk']}")


def main() -> None:
    parser = argparse.ArgumentParser(description="PhishDetector CLI or web launcher")
    parser.add_argument("paths", nargs="*", help="One or more .eml files or a directory containing .eml files")
    parser.add_argument("--limit", type=int, default=None, help="Maximum number of files to scan")
    parser.add_argument("--web", action="store_true", help="Force the Flask web dashboard to start")
    args = parser.parse_args()

    if args.paths:
        results = scan_paths(args.paths, limit=args.limit)
        _print_terminal_results(results)
        return

    if args.web:
        app = create_app()
        app.run(host="0.0.0.0", port=5000, debug=True)
        return

    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)


if __name__ == "__main__":
    main()