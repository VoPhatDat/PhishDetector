from __future__ import annotations

from typing import Any


def build_scan_summary(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate batch scan results into a final summary table payload."""
    summary = {
        "total_files": len(results),
        "high": 0,
        "medium": 0,
        "low": 0,
        "average_risk": 0,
        "max_risk": 0,
    }

    if results:
        summary["average_risk"] = round(sum(item.get("risk_score", 0) for item in results) / len(results), 2)
        summary["max_risk"] = max(item.get("risk_score", 0) for item in results)

    for item in results:
        level = str(item.get("level", "low")).lower()
        if level == "high":
            summary["high"] += 1
        elif level == "medium":
            summary["medium"] += 1
        else:
            summary["low"] += 1

    return summary
