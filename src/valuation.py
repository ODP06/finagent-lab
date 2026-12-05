"""Educational valuation tools. All rates are decimals (10% = 0.10)."""

from math import isfinite


def _validate(*values):
    if not all(isfinite(value) for value in values):
        raise ValueError("Inputs must be finite numbers.")


def capm(risk_free_rate, beta, market_return):
    """Calculate the required return on equity."""
    _validate(risk_free_rate, beta, market_return)
    return risk_free_rate + beta * (market_return - risk_free_rate)


def wacc(equity, debt, cost_of_equity, cost_of_debt, tax_rate):
    """Calculate WACC using market values of equity and debt."""
    _validate(equity, debt, cost_of_equity, cost_of_debt, tax_rate)
    if equity < 0 or debt < 0 or equity + debt <= 0:
        raise ValueError("Capital values must be nonnegative with a positive total.")
    if cost_of_debt < 0 or not 0 <= tax_rate <= 1:
        raise ValueError("Invalid debt cost or tax rate.")

    total = equity + debt
    return (
        equity / total * cost_of_equity
        + debt / total * cost_of_debt * (1 - tax_rate)
    )


def dcf(free_cash_flows, discount_rate, terminal_growth):
    """Value unlevered free cash flows using year-end discounting."""
    flows = list(free_cash_flows)
    if not flows:
        raise ValueError("Provide at least one forecast cash flow.")
    _validate(*flows, discount_rate, terminal_growth)
    if not -1 < terminal_growth < discount_rate:
        raise ValueError("Growth must exceed -100% and be below WACC.")
    if flows[-1] <= 0:
        raise ValueError("Final forecast cash flow must be positive.")

    pv_flows = [
        flow / (1 + discount_rate) ** year
        for year, flow in enumerate(flows, start=1)
    ]
    terminal_value = flows[-1] * (1 + terminal_growth) / (
        discount_rate - terminal_growth
    )
    pv_terminal = terminal_value / (1 + discount_rate) ** len(flows)

    return {
        "pv_forecast_cash_flows": sum(pv_flows),
        "terminal_value": terminal_value,
        "pv_terminal_value": pv_terminal,
        "enterprise_value": sum(pv_flows) + pv_terminal,
    }


def equity_value(enterprise_value, debt, cash):
    """Simplified bridge from enterprise value to equity value."""
    _validate(enterprise_value, debt, cash)
    if debt < 0 or cash < 0:
        raise ValueError("Debt and cash must be nonnegative.")
    return enterprise_value - debt + cash


def sensitivity_analysis(free_cash_flows, discount_rates, growth_rates):
    """Return enterprise values for each WACC and growth combination."""
    flows = list(free_cash_flows)
    rates = list(discount_rates)
    growth = list(growth_rates)
    _validate(*rates, *growth)
    return {
        "discount_rates": rates,
        "growth_rates": growth,
        "enterprise_values": [
            [
                dcf(flows, rate, g)["enterprise_value"]
                if -1 < g < rate else None
                for g in growth
            ]
            for rate in rates
        ],
    }


if __name__ == "__main__":
    ke = capm(0.04, 1.2, 0.10)
    discount = wacc(600, 400, ke, 0.06, 0.25)
    result = dcf([100, 110, 120], discount, 0.03)
    print(f"Cost of equity: {ke:.2%}")
    print(f"WACC: {discount:.2%}")
    print(f"Enterprise value: ${result['enterprise_value']:,.2f}M")
    print(f"Equity value: ${equity_value(result['enterprise_value'], 400, 50):,.2f}M")
