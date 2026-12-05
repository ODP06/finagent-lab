import unittest
from src.comparison import build_comparison


def sample(ticker, revenue=1000, currency="USD",
           start="2025-01-01", end="2025-12-31"):
    report = {
        "company": {"ticker": ticker, "name": ticker + " Inc."},
        "currency": currency,
        "period_start": start,
        "period_end": end,
        "financials": {
            "revenue": {"value": revenue},
            "net_income": {"value": 100},
        },
        "ratios": {"net_margin_pct": 10, "current_ratio": 2},
        "filing_url": "https://www.sec.gov/example/" + ticker,
    }
    history = [{"period_end": end, "revenue_growth_pct": 20}]
    return report, history


class TestComparison(unittest.TestCase):
    def test_company_metrics(self):
        result = build_comparison([sample("AAA"), sample("BBB", 2000)])
        self.assertEqual(len(result["companies"]), 2)
        self.assertEqual(result["companies"][1]["revenue"], 2000)
        self.assertFalse(result["different_reporting_periods"])

    def test_duplicate_tickers(self):
        result = build_comparison([sample("AAA"), sample("AAA"), sample("BBB")])
        self.assertEqual(len(result["companies"]), 2)

    def test_insufficient_companies(self):
        with self.assertRaises(ValueError):
            build_comparison([sample("AAA")])

    def test_mixed_currencies(self):
        with self.assertRaises(ValueError):
            build_comparison([sample("AAA"), sample("BBB", currency="EUR")])

    def test_different_reporting_periods(self):
        result = build_comparison([
            sample("AAA"),
            sample("BBB", start="2024-07-01", end="2025-06-30"),
        ])
        self.assertTrue(result["different_reporting_periods"])

    def test_missing_metrics(self):
        result = build_comparison([sample("AAA"), sample("BBB")])
        self.assertIsNone(result["companies"][0]["total_assets"])
        self.assertIsNone(result["companies"][0]["gross_margin_pct"])

    def test_matching_growth_period(self):
        report, history = sample("AAA")
        history.append({"period_end": "2024-12-31", "revenue_growth_pct": 99})
        result = build_comparison([(report, history), sample("BBB")])
        self.assertEqual(result["companies"][0]["revenue_growth_pct"], 20)

    def test_source_traceability(self):
        result = build_comparison([sample("AAA"), sample("BBB")])
        self.assertEqual(result["companies"][0]["filing_url"],
                         "https://www.sec.gov/example/AAA")


if __name__ == "__main__":
    unittest.main()
