from typing import Dict, Any


class AttachmentAnalyzer:
    """Detect suspicious attachment characteristics."""

    def analyze(self, attachments: list) -> Dict[str, Any]:
        findings = {
            "attachments": attachments,
            "double_extension": False,
            "macro": False,
            "executable": False,
            "score": 0,
        }

        for item in attachments:
            filename = str(item.get("filename", "")).lower()
            if filename.count(".") > 1:
                findings["double_extension"] = True
                findings["score"] += 8
            if filename.endswith((".exe", ".dll", ".bat", ".ps1")):
                findings["executable"] = True
                findings["score"] += 20
            if filename.endswith((".docm", ".xlsm", ".pptm")):
                findings["macro"] = True
                findings["score"] += 12

        return findings
