"""Extract a consistent annual financial snapshot from SEC company facts."""

from datetime import date
from math import isfinite

FLOW_TAGS = {
    "revenue": (
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "Revenues", "SalesRevenueNet"
    ),
    "net_income": ("NetIncomeLoss",),
    "operating_income": ("OperatingIncomeLoss",),
    "cost_of_goods_sold": (
        "CostOfGoodsAndServicesSold", "CostOfRevenue"
    ),
}

BALANCE_TAGS = {
    "total_assets": ("Assets",),
    "total_liabilities": ("Liabilities",),
    "shareholders_equity": ("StockholdersEquity",),
    "current_assets": ("AssetsCurrent",),
    "current_liabilities": ("LiabilitiesCurrent",),
}


def annual_snapshot(payload):
    """Return USD facts from one original 10-K, or None for missing metrics."""
    gaap = payload.get("facts", {}).get("us-gaap", {})

    def rows(tag):
        return [
            r for r in gaap.get(tag, {}).get("units", {}).get("USD", [])
            if r.get("form") == "10-K"
            and r.get("accn")
            and r.get("end")
            and r.get("filed")
            and isinstance(r.get("val"), (int, float))
            and isfinite(r["val"])
        ]

    assets = [r for r in rows("Assets") if not r.get("start")]

    if not assets:
        raise ValueError("No supported annual USD balance sheet found.")

    anchor = max(
        assets,
        key=lambda r: (r["end"], r["filed"], r["accn"])
    )

    end, accession = anchor["end"], anchor["accn"]

    def same_filing(r):
        return r["end"] == end and r["accn"] == accession

    starts = set()

    for tags in FLOW_TAGS.values():
        for tag in tags:
            for r in rows(tag):
                if same_filing(r) and r.get("start"):
                    days = (
                        date.fromisoformat(end)
                        - date.fromisoformat(r["start"])
                    ).days + 1

                    if 335 <= days <= 395:
                        starts.add(r["start"])

    if len(starts) != 1:
        raise ValueError("Annual reporting period missing or ambiguous.")

    start = starts.pop()

    def extract(tags, period_start):
        for tag in tags:
            matches = [
                r for r in rows(tag)
                if same_filing(r)
                and r.get("start") == period_start
            ]

            if matches:
                values = {r["val"] for r in matches}

                if len(values) != 1:
                    return None

                return {
                    "value": values.pop(),
                    "tag": tag
                }

        return None

    metrics = {
        name: extract(tags, start)
        for name, tags in FLOW_TAGS.items()
    }

    metrics.update({
        name: extract(tags, None)
        for name, tags in BALANCE_TAGS.items()
    })

    return {
        "period_start": start,
        "period_end": end,
        "currency": "USD",
        "form": "10-K",
        "filed": anchor["filed"],
        "accession": accession,
        "metrics": metrics,
    }
