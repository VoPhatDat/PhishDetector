from __future__ import annotations

from pathlib import Path
from typing import Iterable, List

from analyzer.attachment_analyzer import AttachmentAnalyzer
from analyzer.dkim_checker import DKIMChecker
from analyzer.dmarc_checker import DMARCChecker
from analyzer.entropy_analyzer import EntropyAnalyzer
from analyzer.header_analyzer import HeaderAnalyzer
from analyzer.spf_checker import SPFChecker
from analyzer.url_analyzer import URLAnalyzer
from parser.email_parser import EmailParser
from scorer.risk_engine import RiskEngine
from utils.summary import build_scan_summary


def analyze_email(email) -> tuple[dict, dict]:
    """Run all email analysis modules and return normalized analysis payload plus risk result."""
    header_analysis = HeaderAnalyzer().analyze(email)
    auth_results = header_analysis.get("authentication_results")

    spf = SPFChecker().check(auth_results)
    dkim = DKIMChecker().check(auth_results)
    dmarc = DMARCChecker().check(auth_results)
    url_analysis = URLAnalyzer().analyze(email.body_text + " " + email.body_html)
    attachment_analysis = AttachmentAnalyzer().analyze([attachment.__dict__ for attachment in email.attachments])
    entropy_analysis = EntropyAnalyzer().analyze(email.subject or "")

    analysis = {
        "spf_score": spf.get("score", 0),
        "dkim_score": dkim.get("score", 0),
        "dmarc_score": dmarc.get("score", 0),
        "url_score": url_analysis.get("score", 0),
        "attachment_score": attachment_analysis.get("score", 0),
        "entropy_score": entropy_analysis.get("score", 0),
        "header": header_analysis,
        "url": url_analysis,
        "attachment": attachment_analysis,
        "entropy": entropy_analysis,
    }

    risk = RiskEngine().score(analysis)
    return analysis, risk


def scan_email_file(file_path: str | Path) -> dict:
    """Scan a single .eml file and return a structured result payload."""
    email = EmailParser().parse(str(file_path))
    analysis, risk = analyze_email(email)

    return {
        "path": str(file_path),
        "risk_score": risk["risk_score"],
        "level": risk["level"],
        "subject": email.subject,
        "sender": email.sender,
        "recipient": email.recipient,
        "date": email.date,
        "attachments": [attachment.filename for attachment in email.attachments],
        "analysis": analysis,
    }


def scan_email_directory(directory: str | Path, limit: int | None = None) -> List[dict]:
    """Scan multiple .eml files in a directory, optionally capped by limit."""
    root = Path(directory)
    files = sorted(path for path in root.glob("*.eml") if path.is_file())

    if limit is not None:
        files = files[: max(limit, 0)]

    return [scan_email_file(path) for path in files]


def scan_paths(paths: Iterable[str | Path], limit: int | None = None) -> List[dict]:
    """Scan a collection of file paths or directories and return a batch result list."""
    results = []
    processed = 0

    for path in paths:
        candidate = Path(path)
        if candidate.is_dir():
            batch = scan_email_directory(candidate, limit=None if limit is None else max(limit - processed, 0))
            results.extend(batch)
            processed += len(batch)
            if limit is not None and processed >= limit:
                break
        elif candidate.is_file() and candidate.suffix.lower() == ".eml":
            results.append(scan_email_file(candidate))
            processed += 1
            if limit is not None and processed >= limit:
                break

    return results


__all__ = [
    "analyze_email",
    "scan_email_file",
    "scan_email_directory",
    "scan_paths",
    "build_scan_summary",
]
