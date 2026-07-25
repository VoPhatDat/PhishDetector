import tempfile
import unittest
from pathlib import Path

from api.rest_api import create_app
from utils.scanner import build_scan_summary, scan_email_directory, scan_email_file


class BatchScanTest(unittest.TestCase):
    def test_scan_single_file(self):
        result = scan_email_file(Path("samples/sample.eml"))
        self.assertIn("risk_score", result)
        self.assertIn("level", result)

    def test_scan_directory_limit(self):
        result = scan_email_directory(Path("samples"), limit=1)
        self.assertEqual(len(result), 1)
        self.assertIn("risk_score", result[0])

    def test_web_upload_multiple_files(self):
        app = create_app()
        client = app.test_client()

        with tempfile.NamedTemporaryFile(suffix=".eml", delete=False) as temp_file:
            temp_file.write(Path("samples/sample.eml").read_bytes())
            temp_file.flush()
            temp_file_path = temp_file.name

        with open(temp_file_path, "rb") as email_file:
            response = client.post(
                "/scan",
                data={"email": (email_file, "sample.eml")},
                content_type="multipart/form-data",
            )

        self.assertEqual(response.status_code, 200)
        self.assertIn("PhishDetector Dashboard", response.get_data(as_text=True))

    def test_build_scan_summary_contains_counts(self):
        results = [
            {"risk_score": 10, "level": "low"},
            {"risk_score": 70, "level": "high"},
            {"risk_score": 45, "level": "medium"},
        ]
        summary = build_scan_summary(results)

        self.assertEqual(summary["total_files"], 3)
        self.assertEqual(summary["high"], 1)
        self.assertEqual(summary["medium"], 1)
        self.assertEqual(summary["low"], 1)


if __name__ == "__main__":
    unittest.main()
