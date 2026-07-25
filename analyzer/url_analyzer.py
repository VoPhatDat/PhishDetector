import re
from typing import Dict, Any


class URLAnalyzer:
    """Inspect URLs embedded in email content for common phishing indicators."""

    def analyze(self, text: str) -> Dict[str, Any]:
        findings: Dict[str, Any] = {
            "urls": [],
            "has_ip_url": False,
            "has_shortener": False,
            "has_punycode": False,
            "has_suspicious_tld": False,
            "has_homograph": False,
            "score": 0,
        }

        urls = re.findall(r"https?://[^\s]+", text)
        findings["urls"] = urls

        for url in urls:
            if re.search(r"\d+\.\d+\.\d+\.\d+", url):
                findings["has_ip_url"] = True
                findings["score"] += 15
            if any(short in url for short in ["bit.ly", "tinyurl.com", "t.co", "goo.gl"]):
                findings["has_shortener"] = True
                findings["score"] += 10
            if "xn--" in url:
                findings["has_punycode"] = True
                findings["score"] += 5
            if url.endswith((".tk", ".cf", ".ml", ".ga")):
                findings["has_suspicious_tld"] = True
                findings["score"] += 10

        return findings
