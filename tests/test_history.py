import unittest

from src.history import build_history


def sample_history():
    tags = {
        "Assets": [],
        "Revenues": [],
        "NetIncomeLoss": [],
        "OperatingIncomeLoss": [],
    }

    for year, revenue, income in [
        (2023, 1000, 100),
        (2024, 1200, 150),
        (2025, 1500, 200),
    ]:
        base = {
            "end": f"{year}-12-31",
            "filed": f"{year + 1}-02-01",
            "form": "10-K",
            "accn": f"0000000123-{year + 1 - 2000:02d}-000001",
        }

        tags["Assets"].append(dict(base, val=2000))

        for tag, value in [
            ("Revenues", revenue),
            ("NetIncomeLoss", income),
            ("OperatingIncomeLoss", income + 50),
        ]:
            tags[tag].append(
                dict(base, val=value, start=f"{year}-01-01")
            )

    return {
        "company": {
            "name": "Demo Company",
            "ticker": "DEMO",
            "cik": "0000000123",
        },
        "source": "https://data.sec.gov/example",
        "facts": {
            "facts": {
                "us-gaap": {
                    tag: {"units": {"USD": rows}}
                    for tag, rows in tags.items()
                }
            }
        },
    }


class TestHistory(unittest.TestCase):

    def test_chronological_order(self):
        rows = build_history(sample_history())

        self.assertEqual(
            [r["period_end"] for r in rows],
            ["2023-12-31", "2024-12-31", "2025-12-31"]
        )

    def test_revenue_growth(self):
        rows = build_history(sample_history())

        self.assertIsNone(rows[0]["revenue_growth_pct"])
        self.assertAlmostEqual(rows[1]["revenue_growth_pct"], 20)
        self.assertAlmostEqual(rows[2]["revenue_growth_pct"], 25)

    def test_net_margin(self):
        rows = build_history(sample_history())
        self.assertAlmostEqual(rows[0]["net_margin_pct"], 10)

    def test_history_limit(self):
        rows = build_history(sample_history(), limit=2)

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["period_end"], "2024-12-31")

    def test_missing_metric(self):
        result = sample_history()
        del result["facts"]["facts"]["us-gaap"]["NetIncomeLoss"]

        rows = build_history(result)

        self.assertIsNone(rows[0]["net_income"])
        self.assertIsNone(rows[0]["net_margin_pct"])

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            build_history(sample_history(), limit=0)

    def test_source_traceability(self):
        rows = build_history(sample_history())

        self.assertTrue(
            rows[0]["filing_url"].endswith(
                "0000000123-24-000001-index.htm"
            )
        )

    def test_quarterly_data_excluded(self):
        result = sample_history()
        revenues = result["facts"]["facts"]["us-gaap"]["Revenues"]
        revenues["units"]["USD"].append({
            "val": 9999,
            "start": "2025-10-01",
            "end": "2025-12-31",
            "filed": "2026-02-01",
            "form": "10-Q",
            "accn": "quarterly",
        })

        rows = build_history(result)

        self.assertEqual(rows[-1]["revenue"], 1500)


if __name__ == "__main__":
    unittest.main()
