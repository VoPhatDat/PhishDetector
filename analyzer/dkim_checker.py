from typing import Dict, Any


class DKIMChecker:
    """Classify DKIM verification status."""

    def check(self, authentication_results: str | None) -> Dict[str, Any]:
        if not authentication_results:
            return {"result": "unknown", "score": 0}

        lowered = authentication_results.lower()
        if "dkim=pass" in lowered:
            return {"result": "pass", "score": 0}
        if "dkim=fail" in lowered:
            return {"result": "fail", "score": 25}
        if "dkim=permerror" in lowered:
            return {"result": "permerror", "score": 10}

        return {"result": "unknown", "score": 0}
