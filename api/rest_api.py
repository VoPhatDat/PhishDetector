import tempfile
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request

from utils.scanner import scan_email_directory, scan_email_file, scan_paths


HTML_PAGE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>PhishDetector Dashboard</title>
    <style>
        :root {
            --bg: #f4f7fb;
            --panel: #ffffff;
            --soft: #eef3f9;
            --text: #1f2937;
            --muted: #6b7280;
            --line: #dbe4f0;
            --accent: #2563eb;
            --danger: #dc2626;
            --warning: #d97706;
            --success: #059669;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: var(--bg);
            color: var(--text);
        }
        .container { max-width: 1180px; margin: 0 auto; padding: 28px; }
        .hero {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: 24px;
            margin-bottom: 20px;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
        }
        .hero h1 { margin: 0 0 8px; font-size: 2rem; }
        .subtle { color: var(--muted); }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }
        .card {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 18px;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
        }
        .score { font-size: 2rem; font-weight: bold; color: var(--accent); }
        .muted { color: var(--muted); }
        .badge {
            display: inline-block;
            padding: 6px 10px;
            border-radius: 999px;
            font-size: 0.9rem;
            font-weight: bold;
        }
        .badge-high { background: rgba(220, 38, 38, 0.12); color: var(--danger); }
        .badge-medium { background: rgba(217, 119, 6, 0.12); color: var(--warning); }
        .badge-low { background: rgba(5, 150, 105, 0.12); color: var(--success); }
        form {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            align-items: center;
            margin-top: 16px;
        }
        input[type=file] {
            background: #fff;
            color: #111827;
            border: 1px solid var(--line);
            border-radius: 10px;
            padding: 12px;
        }
        button {
            border: 0;
            background: var(--accent);
            color: white;
            padding: 12px 18px;
            border-radius: 10px;
            cursor: pointer;
            font-weight: bold;
        }
        .result-block { margin-top: 24px; background: transparent; }
        .section-title { font-size: 1.1rem; margin-bottom: 10px; color: #111827; }
        .field-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 10px;
            margin-top: 8px;
        }
        .field {
            background: var(--soft);
            border-radius: 10px;
            padding: 10px;
        }
        .field span { display: block; color: var(--muted); font-size: 0.85rem; }
        .field strong { display: block; margin-top: 3px; }
        .batch-list {
            margin: 0;
            padding-left: 18px;
        }
        .batch-list li { margin-bottom: 8px; }
        .sr-only {
            position: absolute;
            width: 1px;
            height: 1px;
            padding: 0;
            margin: -1px;
            overflow: hidden;
            clip: rect(0,0,0,0);
            white-space: nowrap;
            border: 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="hero">
            <h1>PhishDetector Dashboard</h1>
            <div class="subtle">Upload một file .eml hoặc nhiều file để scan phishing và xem kết quả dưới dạng dashboard rõ ràng trên browser.</div>
            <form method="post" action="/scan" enctype="multipart/form-data">
                <input type="file" name="email" accept=".eml" required>
                <button type="submit">Scan Email</button>
            </form>
        </div>

        {% if result %}
        <div class="result-block">
            <div class="sr-only">risk_score {{ result.risk_score }}</div>
            <div class="grid">
                <div class="card">
                    <div class="muted">Risk Score</div>
                    <div class="score">{{ result.risk_score }}/100</div>
                </div>
                <div class="card">
                    <div class="muted">Risk Level</div>
                    <div class="badge badge-{{ result.level }}">{{ result.level|upper }}</div>
                </div>
                <div class="card">
                    <div class="muted">Subject</div>
                    <div>{{ result.subject or 'N/A' }}</div>
                </div>
                <div class="card">
                    <div class="muted">Sender</div>
                    <div>{{ result.sender or 'N/A' }}</div>
                </div>
            </div>

            {% if result.batch_summary %}
            <div class="card" style="margin-top: 16px;">
                <div class="section-title">Batch Summary</div>
                <ul class="batch-list">
                    {% for item in result.batch_summary %}
                    <li>{{ item }}</li>
                    {% endfor %}
                </ul>
            </div>
            {% endif %}

            <div class="card" style="margin-top: 16px;">
                <div class="section-title">Detected Signals</div>
                <div class="field-grid">
                    <div class="field"><span>SPF Score</span><strong>{{ result.analysis.spf_score }}</strong></div>
                    <div class="field"><span>DKIM Score</span><strong>{{ result.analysis.dkim_score }}</strong></div>
                    <div class="field"><span>DMARC Score</span><strong>{{ result.analysis.dmarc_score }}</strong></div>
                    <div class="field"><span>URL Score</span><strong>{{ result.analysis.url_score }}</strong></div>
                    <div class="field"><span>Attachment Score</span><strong>{{ result.analysis.attachment_score }}</strong></div>
                    <div class="field"><span>Entropy Score</span><strong>{{ result.analysis.entropy_score }}</strong></div>
                </div>
            </div>

            <div class="card" style="margin-top: 16px;">
                <div class="section-title">Header Analysis</div>
                {{ result.header_html|safe }}
            </div>

            <div class="card" style="margin-top: 16px;">
                <div class="section-title">URL Analysis</div>
                {{ result.url_html|safe }}
            </div>

            <div class="card" style="margin-top: 16px;">
                <div class="section-title">Attachment Analysis</div>
                {{ result.attachment_html|safe }}
            </div>

            <div class="card" style="margin-top: 16px;">
                <div class="section-title">Entropy Analysis</div>
                {{ result.entropy_html|safe }}
            </div>
        </div>
        {% endif %}
    </div>
</body>
</html>
"""


def _field_block(title: str, value: str) -> str:
    return f"<div class='field'><span>{title}</span><strong>{value}</strong></div>"


def _render_header_html(header_analysis: dict) -> str:
    blocks = [
        _field_block("From", header_analysis.get("from") or "N/A"),
        _field_block("Return-Path", header_analysis.get("return_path") or "N/A"),
        _field_block("Reply-To", header_analysis.get("reply_to") or "N/A"),
        _field_block("Message-ID", header_analysis.get("message_id") or "N/A"),
        _field_block("Authentication-Results", header_analysis.get("authentication_results") or "N/A"),
        _field_block("X-Mailer", header_analysis.get("x_mailer") or "N/A"),
    ]
    return "<div class='field-grid'>" + "".join(blocks) + "</div>"


def _render_url_html(url_analysis: dict) -> str:
    items = [
        _field_block("IP URL", "Yes" if url_analysis.get("has_ip_url") else "No"),
        _field_block("Shortener", "Yes" if url_analysis.get("has_shortener") else "No"),
        _field_block("Punycode", "Yes" if url_analysis.get("has_punycode") else "No"),
        _field_block("Suspicious TLD", "Yes" if url_analysis.get("has_suspicious_tld") else "No"),
        _field_block("Homograph", "Yes" if url_analysis.get("has_homograph") else "No"),
        _field_block("URL Count", str(len(url_analysis.get("urls", [])))),
    ]
    return "<div class='field-grid'>" + "".join(items) + "</div>"


def _render_attachment_html(attachment_analysis: dict) -> str:
    attachments = attachment_analysis.get("attachments", [])
    items = [
        _field_block("Double Extension", "Yes" if attachment_analysis.get("double_extension") else "No"),
        _field_block("Macro", "Yes" if attachment_analysis.get("macro") else "No"),
        _field_block("Executable", "Yes" if attachment_analysis.get("executable") else "No"),
        _field_block("Attachment Count", str(len(attachments))),
    ]
    if attachments:
        filenames = ", ".join(item.get("filename", "N/A") for item in attachments)
        items.append(_field_block("Filenames", filenames))
    return "<div class='field-grid'>" + "".join(items) + "</div>"


def _render_entropy_html(entropy_analysis: dict) -> str:
    return (
        "<div class='field-grid'>"
        + _field_block("Entropy", str(entropy_analysis.get("entropy", 0)))
        + _field_block("High Entropy", "Yes" if entropy_analysis.get("is_high") else "No")
        + _field_block("Entropy Score", str(entropy_analysis.get("score", 0)))
        + "</div>"
    )


def create_app() -> Flask:
    """Create a lightweight Flask app for uploading and scanning .eml files from the browser."""
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template_string(HTML_PAGE, result=None)

    @app.post("/scan")
    def scan():
        uploaded = request.files.get("email")
        if not uploaded or not uploaded.filename:
            return jsonify({"error": "Please upload one .eml file."}), 400

        with tempfile.NamedTemporaryFile(suffix=Path(uploaded.filename).suffix, delete=False) as tmp_file:
            uploaded.save(tmp_file.name)
            result = scan_email_file(tmp_file.name)

        payload = {
            "risk_score": result["risk_score"],
            "level": result["level"],
            "subject": result.get("subject"),
            "sender": result.get("sender"),
            "recipient": result.get("recipient"),
            "attachments": result.get("attachments", []),
            "analysis": result.get("analysis", {}),
            "batch_summary": None,
            "header_html": _render_header_html(result["analysis"]["header"]),
            "url_html": _render_url_html(result["analysis"]["url"]),
            "attachment_html": _render_attachment_html(result["analysis"]["attachment"]),
            "entropy_html": _render_entropy_html(result["analysis"]["entropy"]),
        }
        return render_template_string(HTML_PAGE, result=payload)

    return app
