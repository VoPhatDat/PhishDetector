from typing import Dict, Any


class RiskEngine:
    """Aggregate detector scores into a single phishing risk profile."""

    def score(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        risk_score = 0

        # Base scoring from mail authentication
        risk_score += analysis.get("spf_score", 0)
        risk_score += analysis.get("dkim_score", 0)
        risk_score += analysis.get("dmarc_score", 0)

        # URL and attachment risks
        risk_score += analysis.get("url_score", 0)
        risk_score += analysis.get("attachment_score", 0)
        risk_score += analysis.get("entropy_score", 0)

        if risk_score >= 70:
            level = "high"
        elif risk_score >= 40:
            level = "medium"
        else:
            level = "low"

        return {
            "risk_score": min(risk_score, 100),
            "level": level,
            "analysis": analysis,
        }
