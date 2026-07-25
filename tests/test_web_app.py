import tempfile
import unittest
from pathlib import Path

from api.rest_api import create_app


class WebAppTest(unittest.TestCase):
    def test_root_and_scan_route(self):
        app = create_app()
        client = app.test_client()

        response = client.get("/")
        self.assertEqual(response.status_code, 200)

        with tempfile.NamedTemporaryFile(suffix=".eml", delete=False) as temp_file:
            temp_file.write(Path("samples/sample.eml").read_bytes())
            temp_file.flush()

            with open(temp_file.name, "rb") as email_file:
                response = client.post(
                    "/scan",
                    data={"email": (email_file, "sample.eml")},
                    content_type="multipart/form-data",
                )

        self.assertEqual(response.status_code, 200)
        self.assertIn("risk_score", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
