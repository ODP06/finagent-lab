"""Financial ratios calculated from user-supplied financial statements."""

from math import isfinite


def _divide(numerator, denominator):
    if not isfinite(numerator) or not isfinite(denominator):
        raise ValueError("Inputs must be finite numbers.")
    if denominator <= 0:
        raise ValueError("Denominator must be greater than zero.")
    return numerator / denominator


def gross_margin(revenue, cost_of_goods_sold):
    """Return gross profit as a percentage of revenue."""
    return 100 * _divide(revenue - cost_of_goods_sold, revenue)


def operating_margin(operating_income, revenue):
    """Return operating income as a percentage of revenue."""
    return 100 * _divide(operating_income, revenue)


def net_margin(net_income, revenue):
    """Return net income as a percentage of revenue."""
    return 100 * _divide(net_income, revenue)


def current_ratio(current_assets, current_liabilities):
    """Return current assets divided by current liabilities."""
    return _divide(current_assets, current_liabilities)


def debt_to_equity(total_debt, shareholders_equity):
    """Return interest-bearing debt divided by shareholders' equity."""
    return _divide(total_debt, shareholders_equity)


if __name__ == "__main__":
    # Fictional company data, all amounts in the same currency and units.
    print(f"Gross margin: {gross_margin(1000, 600):.2f}%")
    print(f"Operating margin: {operating_margin(200, 1000):.2f}%")
    print(f"Net margin: {net_margin(150, 1000):.2f}%")
    print(f"Current ratio: {current_ratio(500, 250):.2f}x")
    print(f"Debt-to-equity: {debt_to_equity(300, 600):.2f}x")
