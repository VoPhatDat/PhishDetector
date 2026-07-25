from typing import Dict, Any


class SPFChecker:
    """Classify SPF result into the expected policy values."""

    def check(self, authentication_results: str | None) -> Dict[str, Any]:
        if not authentication_results:
            return {"result": "unknown", "score": 0}

        lowered = authentication_results.lower()
        if "spf=pass" in lowered:
            return {"result": "pass", "score": 0}
        if "spf=softfail" in lowered:
            return {"result": "softfail", "score": 20}
        if "spf=fail" in lowered:
            return {"result": "fail", "score": 30}
        if "spf=neutral" in lowered:
            return {"result": "neutral", "score": 10}

        return {"result": "unknown", "score": 0}
