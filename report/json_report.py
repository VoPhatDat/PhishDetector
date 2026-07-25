import json
from typing import Dict, Any


def render_json_report(result: Dict[str, Any]) -> str:
    """Render the scan result as JSON."""
    return json.dumps(result, indent=2, ensure_ascii=False)
