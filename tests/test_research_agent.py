import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from src.research_agent import make_prompt, generate_analysis, DEFAULT_MODEL

REPORT = {
    "company": {"ticker": "DEMO"},
    "period_end": "2025-12-31",
    "filing_url": "https://www.sec.gov/example",
    "financials": {"revenue": {"value": 1000}},
    "ratios": {"net_margin_pct": None},
}


class TestResearchAgent(unittest.TestCase):
    def test_prompt_contains_evidence(self):
        prompt = make_prompt(REPORT)
        for value in ("DEMO", "2025-12-31", "1000", REPORT["filing_url"]):
            self.assertIn(value, prompt)
        self.assertIn('"net_margin_pct": null', prompt)

    def test_model_request(self):
        client = Mock()
        client.messages.create.return_value = SimpleNamespace(
            content=[SimpleNamespace(type="text", text="Example summary")],
            stop_reason="end_turn",
        )
        self.assertEqual(generate_analysis(REPORT, client), "Example summary")
        client.messages.create.assert_called_once()
        kwargs = client.messages.create.call_args.kwargs
        self.assertEqual(kwargs["model"], DEFAULT_MODEL)
        self.assertEqual(kwargs["max_tokens"], 1000)
        self.assertIn(REPORT["filing_url"], kwargs["messages"][0]["content"])

    def test_empty_response(self):
        client = Mock()
        client.messages.create.return_value = SimpleNamespace(
            content=[], stop_reason="end_turn"
        )
        with self.assertRaises(ValueError):
            generate_analysis(REPORT, client)

    def test_incomplete_response(self):
        client = Mock()
        client.messages.create.return_value = SimpleNamespace(
            content=[SimpleNamespace(type="text", text="Partial report")],
            stop_reason="max_tokens",
        )
        with self.assertRaises(ValueError):
            generate_analysis(REPORT, client)


if __name__ == "__main__":
    unittest.main()
