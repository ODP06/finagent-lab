"""Historical annual metrics from a single SEC company facts response."""

from datetime import date, timedelta
from math import isfinite

from src.research import build_report
from src.financial_statements import FLOW_TAGS, BALANCE_TAGS


def build_history(result, limit=5):
    if not isinstance(limit, int) or not 1 <= limit <= 10:
        raise ValueError("Choose between 1 and 10 reporting periods.")

    gaap = result["facts"].get("facts", {}).get("us-gaap", {})

    tags = {
        tag
        for group in (FLOW_TAGS, BALANCE_TAGS)
        for names in group.values()
        for tag in names
    }

    assets = gaap.get("Assets", {}).get("units", {}).get("USD", [])

    ends = sorted({
        r["end"] for r in assets
        if r.get("form") == "10-K"
        and not r.get("start")
        and r.get("end")
        and r.get("filed")
        and r.get("accn")
        and isinstance(r.get("val"), (int, float))
        and isfinite(r["val"])
    }, reverse=True)[:limit]

    history = []

    for end in reversed(ends):
        filtered = {
            tag: {"units": {"USD": [
                r for r in gaap.get(tag, {}).get("units", {}).get("USD", [])
                if r.get("end") == end
            ]}}
            for tag in tags
        }

        try:
            report = build_report({
                **result,
                "facts": {
                    "facts": {"us-gaap": filtered}
                }
            })

        except ValueError as error:
            history.append({
                "period_end": end,
                "error": str(error)
            })
            continue

        row = {
            key: report[key]
            for key in (
                "period_start",
                "period_end",
                "filed",
                "filing_url"
            )
        }

        for name in (
            "revenue",
            "net_income",
            "operating_income",
            "total_assets"
        ):
            item = report["financials"].get(name)
            row[name] = item["value"] if item is not None else None

        row["net_margin_pct"] = report["ratios"]["net_margin_pct"]
        row["revenue_growth_pct"] = None

        if history:
            previous = history[-1]
            old = previous.get("revenue")
            new = row["revenue"]

            contiguous = (
                date.fromisoformat(row["period_start"])
                == date.fromisoformat(previous["period_end"])
                + timedelta(days=1)
            )

            if contiguous and old is not None and old > 0 and new is not None:
                row["revenue_growth_pct"] = (new / old - 1) * 100

        history.append(row)

    return history
