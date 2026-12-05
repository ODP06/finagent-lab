"""Compare companies using source-grounded financial reports."""


def build_comparison(company_results):
    """Build comparable financial metrics from company reports."""
    rows = []
    seen = set()

    for report, history in company_results:
        company = report["company"]
        ticker = company["ticker"]

        if ticker in seen:
            continue

        seen.add(ticker)
        financials = report["financials"]
        ratios = report["ratios"]

        def value(name):
            item = financials.get(name)
            return item["value"] if item is not None else None

        latest = next(
            (
                row for row in reversed(history)
                if row["period_end"] == report["period_end"]
            ),
            {}
        )

        rows.append({
            "ticker": ticker,
            "company": company["name"],
            "currency": report["currency"],
            "period_start": report["period_start"],
            "period_end": report["period_end"],
            "revenue": value("revenue"),
            "net_income": value("net_income"),
            "operating_income": value("operating_income"),
            "total_assets": value("total_assets"),
            "total_liabilities": value("total_liabilities"),
            "shareholders_equity": value("shareholders_equity"),
            "gross_margin_pct": ratios.get("gross_margin_pct"),
            "operating_margin_pct": ratios.get("operating_margin_pct"),
            "net_margin_pct": ratios.get("net_margin_pct"),
            "current_ratio": ratios.get("current_ratio"),
            "revenue_growth_pct": latest.get("revenue_growth_pct"),
            "filing_url": report["filing_url"],
        })

    if len(rows) < 2:
        raise ValueError("Provide at least two distinct companies.")

    if len({row["currency"] for row in rows}) != 1:
        raise ValueError("Companies must use the same reporting currency.")

    return {
        "companies": rows,
        "different_reporting_periods": len({
            (row["period_start"], row["period_end"])
            for row in rows
        }) > 1,
        "limitations": [
            "Companies may have different fiscal reporting periods.",
            "Industry differences affect financial ratio comparisons.",
            "Missing financial values are not treated as zero.",
            "Financial ratios alone do not determine investment quality.",
        ],
    }
