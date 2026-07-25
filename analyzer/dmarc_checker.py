from typing import Dict, Any


class DMARCChecker:
    """Classify DMARC policy and alignment."""

    def check(self, authentication_results: str | None) -> Dict[str, Any]:
        if not authentication_results:
            return {"result": "unknown", "score": 0, "policy": "none"}

        lowered = authentication_results.lower()
        if "dmarc=pass" in lowered:
            return {"result": "pass", "score": 0, "policy": "pass"}
        if "dmarc=fail" in lowered:
            return {"result": "fail", "score": 25, "policy": "reject"}
        if "dmarc=quarantine" in lowered or "dmarc=reject" in lowered:
            return {"result": "quarantine", "score": 15, "policy": "quarantine"}

        return {"result": "unknown", "score": 0, "policy": "none"}
