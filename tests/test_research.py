import unittest
from src.research import build_report


def sample_response(revenue=1000):
    accession = "0000000123-26-000001"

    base = {
        "end": "2025-12-31",
        "filed": "2026-02-01",
        "form": "10-K",
        "accn": accession,
    }

    flows = {
        "Revenues": revenue,
        "CostOfRevenue": 600,
        "OperatingIncomeLoss": 200,
        "NetIncomeLoss": 150,
    }

    balances = {
        "Assets": 2000,
        "AssetsCurrent": 500,
        "LiabilitiesCurrent": 250,
    }

    tags = {
        tag: {
            "units": {
                "USD": [
                    dict(base, val=value, start="2025-01-01")
                ]
            }
        }
        for tag, value in flows.items()
    }

    tags.update({
        tag: {"units": {"USD": [dict(base, val=value)]}}
        for tag, value in balances.items()
    })

    return {
        "company": {
            "ticker": "DEMO",
            "name": "Demo Inc.",
            "cik": "0000000123",
        },
        "source": "https://data.sec.gov/api/xbrl/companyfacts/CIK0000000123.json",
        "facts": {"facts": {"us-gaap": tags}},
    }


class TestResearch(unittest.TestCase):

    def test_calculated_ratios(self):
        report = build_report(sample_response())

        self.assertEqual(report["ratios"], {
            "gross_margin_pct": 40,
            "operating_margin_pct": 20,
            "net_margin_pct": 15,
            "current_ratio": 2,
        })

    def test_missing_metric(self):
        data = sample_response()
        del data["facts"]["facts"]["us-gaap"]["CostOfRevenue"]

        self.assertIsNone(
            build_report(data)["ratios"]["gross_margin_pct"]
        )

    def test_zero_revenue(self):
        report = build_report(sample_response(revenue=0))

        self.assertIsNone(report["ratios"]["net_margin_pct"])
        self.assertEqual(report["ratios"]["current_ratio"], 2)

    def test_source_traceability(self):
        report = build_report(sample_response())

        self.assertEqual(report["period_end"], "2025-12-31")
        self.assertEqual(
            report["financials"]["revenue"]["tag"], "Revenues"
        )
        self.assertEqual(
            report["filing_url"],
            "https://www.sec.gov/Archives/edgar/data/123/"
            "000000012326000001/0000000123-26-000001-index.htm"
        )


if __name__ == "__main__":
    unittest.main()
