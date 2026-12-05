"""Build a traceable annual company financial research report."""

import argparse
import json
import os
from urllib.error import URLError

from src.sec_edgar import get_company_facts
from src.financial_statements import annual_snapshot
from src import ratios


def build_report(result):
    """Convert an SEC response into financial facts and calculated ratios."""
    snapshot = annual_snapshot(result["facts"])
    metrics = snapshot["metrics"]

    def calculate(function, *names):
        if any(metrics.get(name) is None for name in names):
            return None
        try:
            return function(*(metrics[name]["value"] for name in names))
        except ValueError:
            return None

    company = result["company"]
    accession = snapshot["accession"]
    cik = int(company["cik"])

    filing_url = (
        f"https://www.sec.gov/Archives/edgar/data/{cik}/"
        f"{accession.replace('-', '')}/{accession}-index.htm"
    )

    return {
        "company": company,
        "period_start": snapshot["period_start"],
        "period_end": snapshot["period_end"],
        "currency": snapshot["currency"],
        "filed": snapshot["filed"],
        "form": snapshot["form"],
        "accession": accession,
        "source": result["source"],
        "filing_url": filing_url,
        "financials": metrics,
        "ratios": {
            "gross_margin_pct": calculate(
                ratios.gross_margin, "revenue", "cost_of_goods_sold"
            ),
            "operating_margin_pct": calculate(
                ratios.operating_margin, "operating_income", "revenue"
            ),
            "net_margin_pct": calculate(
                ratios.net_margin, "net_income", "revenue"
            ),
            "current_ratio": calculate(
                ratios.current_ratio, "current_assets", "current_liabilities"
            ),
        },
        "limitations": [
            "Missing or invalid values are represented as null.",
            "Annual USD US GAAP facts only; amendments are excluded.",
            "Debt-to-equity is omitted until interest-bearing debt is extracted.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticker", help="Stock ticker, such as AAPL")
    args = parser.parse_args()

    email = os.environ.get("SEC_CONTACT_EMAIL") or input("SEC contact email: ")

    try:
        report = build_report(get_company_facts(args.ticker, email))
        print(json.dumps(report, indent=2, allow_nan=False))

    except (URLError, TimeoutError, ValueError) as error:
        parser.exit(1, f"Unable to build report: {error}\n")


if __name__ == "__main__":
    main()
