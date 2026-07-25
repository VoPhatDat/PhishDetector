from typing import Dict, Any


def render_html_report(result: Dict[str, Any]) -> str:
    """Render a simple HTML report for the current scan result."""
    return f"""
    <html>
      <body>
        <h1>PhishDetector Report</h1>
        <p>Risk score: {result.get('risk_score', 0)}/100</p>
        <p>Level: {result.get('level', 'unknown')}</p>
      </body>
    </html>
    """
