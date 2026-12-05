"""Retrieve publicly reported financial data from SEC EDGAR."""

import argparse
import json
import os
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"


def fetch_json(url, contact_email):
    """Request JSON data using an identifying SEC User-Agent."""
    email = contact_email.strip()
    if "@" not in email or any(c.isspace() for c in email):
        raise ValueError("Provide a valid contact email for SEC requests.")

    request = Request(url, headers={
        "User-Agent": f"FinAgent Lab {email}",
        "Accept": "application/json",
    })

    # Keep this sequential client well below the SEC request limit.
    time.sleep(0.25)

    with urlopen(request, timeout=30) as response:
        return json.load(response)


def lookup_company(ticker, contact_email):
    """Find the company name and ten-digit SEC CIK for a ticker."""
    ticker = ticker.strip().upper()

    if not ticker:
        raise ValueError("Enter a stock ticker.")

    companies = fetch_json(TICKERS_URL, contact_email)

    for company in companies.values():
        if company["ticker"].upper() == ticker:
            return {
                "ticker": ticker,
                "name": company["title"],
                "cik": str(company["cik_str"]).zfill(10),
            }

    raise ValueError(f"Ticker not found: {ticker}")


def get_company_facts(ticker, contact_email):
    """Return company details and raw SEC financial facts."""
    company = lookup_company(ticker, contact_email)
    url = FACTS_URL.format(cik=company["cik"])
    facts = fetch_json(url, contact_email)

    return {
        "company": company,
        "source": url,
        "facts": facts
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticker", help="Stock ticker, such as AAPL")
    args = parser.parse_args()

    email = os.environ.get("SEC_CONTACT_EMAIL") or input("SEC contact email: ")

    try:
        result = get_company_facts(args.ticker, email)
        company = result["company"]
        tags = result["facts"].get("facts", {}).get("us-gaap", {})

        print(f"Company: {company['name']}")
        print(f"Ticker: {company['ticker']}")
        print(f"CIK: {company['cik']}")
        print(f"US GAAP financial tags: {len(tags)}")
        print(f"Source: {result['source']}")

    except HTTPError as error:
        parser.exit(1, f"SEC HTTP error: {error.code}. Try again later.\n")

    except (URLError, TimeoutError, ValueError) as error:
        parser.exit(1, f"Unable to retrieve SEC data: {error}\n")


if __name__ == "__main__":
    main()
