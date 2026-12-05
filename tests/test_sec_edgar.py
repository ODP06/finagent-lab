import unittest
from unittest.mock import patch

from src.sec_edgar import (
    fetch_json,
    lookup_company,
    get_company_facts,
)

from src.financial_statements import annual_snapshot

EMAIL = "tester@example.com"

COMPANIES = {
    "0": {
        "ticker": "DEMO",
        "title": "Demo Inc.",
        "cik_str": 123,
    }
}


def fact(value, **overrides):
    return {
        "val": value,
        "end": "2025-12-31",
        "form": "10-K",
        "filed": "2026-02-01",
        "accn": "demo-annual",
        **overrides,
    }


def sample():
    tags = {
        "Assets": [fact(2000)],
        "Revenues": [
            fact(1000, start="2025-01-01"),
            fact(300, start="2025-10-01"),
            fact(999, start="2025-01-01", accn="different"),
        ],
        "NetIncomeLoss": [
            fact(150, start="2025-01-01")
        ],
        "AssetsCurrent": [fact(500)],
        "LiabilitiesCurrent": [fact(250)],
    }

    return {
        "facts": {
            "us-gaap": {
                tag: {"units": {"USD": entries}}
                for tag, entries in tags.items()
            }
        }
    }


class TestSECClient(unittest.TestCase):

    @patch("src.sec_edgar.fetch_json", return_value=COMPANIES)
    def test_lookup(self, mock_fetch):
        company = lookup_company(" demo ", EMAIL)
        self.assertEqual(company["cik"], "0000000123")
        self.assertEqual(company["ticker"], "DEMO")

    @patch("src.sec_edgar.fetch_json", return_value=COMPANIES)
    def test_unknown_ticker(self, mock_fetch):
        with self.assertRaises(ValueError):
            lookup_company("UNKNOWN", EMAIL)

    @patch(
        "src.sec_edgar.fetch_json",
        side_effect=[COMPANIES, {"facts": {}}]
    )
    def test_company_facts(self, mock_fetch):
        result = get_company_facts("DEMO", EMAIL)
        self.assertTrue(
            result["source"].endswith("CIK0000000123.json")
        )
        self.assertEqual(result["facts"], {"facts": {}})

    def test_invalid_email(self):
        with self.assertRaises(ValueError):
            fetch_json("https://example.com", "invalid")


class TestFinancialStatements(unittest.TestCase):

    def test_annual_period_and_filing(self):
        result = annual_snapshot(sample())
        self.assertEqual(
            result["metrics"]["revenue"]["value"], 1000
        )
        self.assertEqual(result["period_start"], "2025-01-01")
        self.assertEqual(result["accession"], "demo-annual")

    def test_balance_sheet(self):
        result = annual_snapshot(sample())
        self.assertEqual(
            result["metrics"]["total_assets"]["value"], 2000
        )
        self.assertEqual(
            result["metrics"]["current_liabilities"]["value"], 250
        )

    def test_missing_metric(self):
        self.assertIsNone(
            annual_snapshot(sample())["metrics"]["operating_income"]
        )

    def test_no_annual_data(self):
        with self.assertRaises(ValueError):
            annual_snapshot({})

    def test_conflicting_values(self):
        data = sample()
        data["facts"]["us-gaap"]["Revenues"]["units"]["USD"].append(
            fact(1100, start="2025-01-01")
        )
        self.assertIsNone(
            annual_snapshot(data)["metrics"]["revenue"]
        )

    def test_ambiguous_period(self):
        data = sample()
        data["facts"]["us-gaap"]["Revenues"]["units"]["USD"].append(
            fact(1100, start="2025-01-02")
        )
        with self.assertRaises(ValueError):
            annual_snapshot(data)


if __name__ == "__main__":
    unittest.main()
