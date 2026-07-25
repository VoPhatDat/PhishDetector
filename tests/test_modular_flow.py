import unittest
from pathlib import Path

from analyzer.header_analyzer import HeaderAnalyzer
from analyzer.risk_engine import RiskEngine
from parser.email_parser import EmailParser


class ModularFlowTest(unittest.TestCase):
    def test_parse_and_analyze_sample_email(self):
        email = EmailParser().parse(Path("samples/sample.eml"))

        self.assertIsNotNone(email.subject)
        self.assertTrue(len(email.headers) > 0)

        analysis = HeaderAnalyzer().analyze(email)
        risk = RiskEngine().score(analysis)

        self.assertIn("risk_score", risk)
        self.assertIn("level", risk)


if __name__ == "__main__":
    unittest.main()
