"""FinAgent Lab interactive financial research dashboard."""

import json
import os
import re
from threading import Lock
from urllib.error import URLError

import streamlit as st

from src.sec_edgar import get_company_facts
from src.research import build_report
from src.history import build_history
from src.comparison import build_comparison
from src.research_agent import make_prompt, SYSTEM_PROMPT
from src.valuation import (
    capm, wacc, dcf, equity_value, sensitivity_analysis
)

st.set_page_config(
    page_title="FinAgent Lab",
    page_icon="📊",
    layout="wide"
)


@st.cache_resource
def request_lock():
    return Lock()


@st.cache_data(ttl=3600, max_entries=100)
def load_report(ticker, _email):
    with request_lock():
        result = get_company_facts(ticker, _email)

    return build_report(result), build_history(result)

def money(value):
    if value is None:
        return "N/A"
    return f"${value:,.2f}"

def compact_money(value):
    if value is None:
        return "N/A"

    for divisor, suffix in [
        (1e12, "T"),
        (1e9, "B"),
        (1e6, "M"),
        (1e3, "K"),
    ]:
        if abs(value) >= divisor:
            return f"${value / divisor:,.2f}{suffix}"

    return f"${value:,.2f}"

def ratio(value, suffix="%"):
    if value is None:
        return "N/A"
    return f"{value:.2f}{suffix}"


st.title("FinAgent Lab")
st.caption("Open-source financial research and valuation tools")

st.sidebar.title("FinAgent Lab")
page = st.sidebar.radio(
    "Navigation",
    ["Company Research", "Company Comparison", "Valuation Lab", "AI Research", "About"]
)

st.sidebar.divider()
st.sidebar.caption("Educational purposes only.")
st.sidebar.markdown(
    "[GitHub Repository](https://github.com/ODP06/finagent-lab)"
)

if page == "Company Research":
    st.header("Company Research")
    st.write(
        "Explore annual financial statements directly from SEC EDGAR."
    )

    email = os.environ.get("SEC_CONTACT_EMAIL", "")

    with st.form("company_search"):
        ticker = st.text_input("Company ticker", "AAPL")
        submitted = st.form_submit_button("Analyze Company")

    if submitted:
        st.session_state.pop("report", None)
        st.session_state.pop("history", None)
        ticker = ticker.strip().upper()

        if not re.fullmatch(r"[A-Z0-9.-]{1,15}", ticker):
            st.error("Enter a valid company ticker.")

        elif not email:
            st.warning(
                "Live SEC access requires the application "
                "operator to configure SEC_CONTACT_EMAIL."
            )
 
        else:
            try:
                with st.spinner("Retrieving SEC financial data..."):
                    report, history = load_report(ticker, email)
                    st.session_state.report = report
                    st.session_state.history = history
            except (URLError, TimeoutError, ValueError):
                st.error(
                    "Unable to retrieve a supported annual report. "
                    "Check the ticker or try again later."
                )

    report = st.session_state.get("report")

    if report:
        company = report["company"]
        financials = report["financials"]
        ratios = report["ratios"]

        def value(name):
            item = financials.get(name)
            return item["value"] if item else None

        st.subheader(f"{company['name']} ({company['ticker']})")
        st.caption(
            f"Fiscal period: {report['period_start']} to "
            f"{report['period_end']} | USD | Form 10-K"
        )

        cols = st.columns(4)
        
        cols[0].metric("Revenue", compact_money(value("revenue")))
        cols[1].metric("Net Income", compact_money(value("net_income")))
        cols[2].metric("Total Assets", compact_money(value("total_assets")))
        cols[3].metric(
            "Operating Income", compact_money(value("operating_income"))
        )

        st.subheader("Financial Ratios")
        cols = st.columns(4)
        cols[0].metric(
            "Gross Margin", ratio(ratios["gross_margin_pct"])
        )
        cols[1].metric(
            "Operating Margin", ratio(ratios["operating_margin_pct"])
        )
        cols[2].metric(
            "Net Margin", ratio(ratios["net_margin_pct"])
        )
        cols[3].metric(
            "Current Ratio", ratio(ratios["current_ratio"], "x")
        )

        st.subheader("Financial Statements")
        st.dataframe([
            {
                "Metric": name.replace("_", " ").title(),
                "Reported USD": money(item["value"]) if item else "N/A",
                "SEC Tag": item["tag"] if item else "Unavailable"
            }
            for name, item in financials.items()
        ], hide_index=True)

        st.subheader("Historical Financial Performance")
        st.caption("Up to five annual reporting periods from SEC EDGAR.")

        history = st.session_state.get("history", [])

        if history:
            chart_rows = []

            for row in history:
                chart_row = {
                    "Period end": row["period_end"]
                }

                for key, label in [
                    ("revenue", "Revenue"),
                    ("net_income", "Net Income"),
                    ("operating_income", "Operating Income"),
                    ("total_assets", "Total Assets"),
                ]:
                    amount = row.get(key)
                    chart_row[label] = (
                        amount / 1e9 if amount is not None else None
                    )

                chart_row["Revenue Growth (%)"] = row.get(
                    "revenue_growth_pct"
                )
                chart_row["Net Margin (%)"] = row.get(
                    "net_margin_pct"
                )

                chart_rows.append(chart_row)

            latest = history[-1]

            cols = st.columns(2)
            cols[0].metric(
                "Latest Annual Revenue Growth",
                ratio(latest.get("revenue_growth_pct"))
            )
            cols[1].metric(
                "Latest Net Profit Margin",
                ratio(latest.get("net_margin_pct"))
            )

            st.markdown("#### Revenue and Earnings")

            series = [
                name for name in (
                    "Revenue", "Net Income", "Operating Income"
                )
                if any(r[name] is not None for r in chart_rows)
            ]

            if series:
                st.bar_chart(
                    chart_rows,
                    x="Period end",
                    y=series,
                    y_label="USD billions",
                    stack=False
                )

            st.markdown("#### Historical Total Assets")

            if any(r["Total Assets"] is not None for r in chart_rows):
                st.bar_chart(
                    chart_rows,
                    x="Period end",
                    y="Total Assets",
                    y_label="USD billions"
                )

            st.markdown("#### Growth and Profitability")

            series = [
                name for name in (
                    "Revenue Growth (%)", "Net Margin (%)"
                )
                if any(r[name] is not None for r in chart_rows)
            ]

            if series:
                st.bar_chart(
                    chart_rows,
                    x="Period end",
                    y=series,
                    y_label="Percent",
                    stack=False
                )

            st.markdown("#### Historical Financial Data")
            st.dataframe(chart_rows, hide_index=True)

            with st.expander("Historical SEC Filing Sources"):
                for row in history:
                    if row.get("filing_url"):
                        st.markdown(
                            f"[Period ended {row['period_end']}]"
                            f"({row['filing_url']})"
                        )
                    else:
                        st.write(
                            row["period_end"],
                            row.get("error", "Unavailable")
                        )

            st.download_button(
                "Download Historical Financial Data",
                json.dumps(history, indent=2, allow_nan=False),
                file_name=f"{company['ticker']}_history.json",
                mime="application/json"
            )

            st.caption(
                "Missing data is not treated as zero. "
                "Historical figures may include comparative values "
                "reported in subsequent 10-K filings."
            )

        else:
            st.info("Historical financial data is unavailable.")

        st.subheader("Source Verification")
        st.write("Filed:", report["filed"])
        st.markdown(f"[Original SEC Filing]({report['filing_url']})")
        st.markdown(f"[SEC Company Facts API]({report['source']})")

        with st.expander("Data limitations"):
            for limitation in report["limitations"]:
                st.write(limitation)

        st.download_button(
            "Download Financial Report",
            json.dumps(report, indent=2, allow_nan=False),
            file_name=f"{company['ticker']}_report.json",
            mime="application/json"
        )


elif page == "Company Comparison":
    st.header("Company Comparison Lab")
    st.write(
        "Compare financial performance across publicly traded "
        "companies using annual SEC financial statements."
    )

    email = os.environ.get("SEC_CONTACT_EMAIL", "")

    with st.form("comparison_search"):
        ticker_input = st.text_input(
            "Enter 2 to 5 stock tickers separated by commas",
            "AAPL, MSFT, NVDA"
        )
        submitted = st.form_submit_button("Compare Companies")

    if submitted:
        st.session_state.pop("comparison", None)

        tickers = list(dict.fromkeys(
            ticker.strip().upper()
            for ticker in ticker_input.split(",")
            if ticker.strip()
        ))

        if not 2 <= len(tickers) <= 5:
            st.error("Enter between 2 and 5 distinct tickers.")

        elif not all(
            re.fullmatch(r"[A-Z0-9.-]{1,15}", ticker)
            for ticker in tickers
        ):
            st.error("One or more tickers are invalid.")

        elif not email:
            st.warning("SEC contact configuration is unavailable.")

        else:
            results = []
            failed = []

            with st.spinner("Retrieving company financial data..."):
                for ticker in tickers:
                    try:
                        results.append(load_report(ticker, email))
                    except (URLError, TimeoutError, ValueError):
                        failed.append(ticker)

            if failed:
                st.warning(
                    "Unable to retrieve data for: "
                    + ", ".join(failed)
                )

            try:
                st.session_state.comparison = {
                    "report": build_comparison(results),
                    "failed": failed,
                }
            except ValueError as error:
                st.error(str(error))

    saved = st.session_state.get("comparison")

    if saved:
        comparison = saved["report"]
        companies = comparison["companies"]

        if saved["failed"]:
            st.caption(
                "Excluded companies: " + ", ".join(saved["failed"])
            )

        if comparison["different_reporting_periods"]:
            st.warning(
                "These companies have different fiscal reporting "
                "periods. Interpret comparisons accordingly."
            )

        st.subheader("Financial Overview")

        metrics = [
            ("Revenue", "revenue", compact_money),
            ("Net Income", "net_income", compact_money),
            ("Operating Income", "operating_income", compact_money),
            ("Total Assets", "total_assets", compact_money),
            ("Total Liabilities", "total_liabilities", compact_money),
            ("Shareholders Equity", "shareholders_equity", compact_money),
            ("Gross Margin", "gross_margin_pct", ratio),
            ("Operating Margin", "operating_margin_pct", ratio),
            ("Net Margin", "net_margin_pct", ratio),
            ("Revenue Growth", "revenue_growth_pct", ratio),
            ("Current Ratio", "current_ratio", lambda x: ratio(x, "x")),
        ]

        table = [{
            "Metric": "Fiscal Period End",
            **{
                c["ticker"]: c["period_end"]
                for c in companies
            }
        }]

        for label, key, formatter in metrics:
            row = {"Metric": label}

            for company in companies:
                row[company["ticker"]] = formatter(
                    company.get(key)
                )

            table.append(row)

        st.dataframe(table, hide_index=True)

        st.subheader("Revenue Comparison")

        st.bar_chart([
            {
                "Company": c["ticker"],
                "Revenue": c["revenue"] / 1e9
                if c["revenue"] is not None else None
            }
            for c in companies
        ], x="Company", y="Revenue", y_label="USD billions")

        st.subheader("Profitability Comparison")

        profitability = [
            {
                "Company": c["ticker"],
                "Gross Margin": c["gross_margin_pct"],
                "Operating Margin": c["operating_margin_pct"],
                "Net Margin": c["net_margin_pct"],
            }
            for c in companies
        ]

        series = [
            name for name in (
                "Gross Margin", "Operating Margin", "Net Margin"
            )
            if any(row[name] is not None for row in profitability)
        ]

        if series:
            st.bar_chart(
                profitability,
                x="Company",
                y=series,
                y_label="Percent",
                stack=False
            )

        st.subheader("Annual Revenue Growth")

        growth_data = [
            {
                "Company": c["ticker"],
                "Revenue Growth": c["revenue_growth_pct"]
            }
            for c in companies
        ]

        if any(
            row["Revenue Growth"] is not None
            for row in growth_data
        ):
            st.bar_chart(
                growth_data,
                x="Company",
                y="Revenue Growth",
                y_label="Percent"
            )
        else:
            st.info("Comparable annual growth data is unavailable.")

        st.subheader("Liquidity Comparison")

        liquidity = [
            {
                "Company": c["ticker"],
                "Current Ratio": c["current_ratio"]
            }
            for c in companies
        ]

        if any(row["Current Ratio"] is not None for row in liquidity):
            st.bar_chart(
                liquidity,
                x="Company",
                y="Current Ratio"
            )

        st.subheader("Original SEC Sources")

        for company in companies:
            st.markdown(
                f"[{company['company']} ({company['ticker']})]"
                f"({company['filing_url']})"
            )
            st.caption(
                f"Fiscal period: {company['period_start']} "
                f"to {company['period_end']}"
            )

        with st.expander("Comparison Limitations"):
            for limitation in comparison["limitations"]:
                st.write(limitation)

        st.download_button(
            "Download Company Comparison",
            json.dumps(saved, indent=2, allow_nan=False),
            file_name="company_comparison.json",
            mime="application/json"
        )

elif page == "Valuation Lab":
    st.header("Valuation Lab")
    st.caption(
        "Illustrative assumptions, not live company valuations. "
        "All monetary inputs are in USD millions."
    )

    st.subheader("Cost of Capital")

    left, right = st.columns(2)

    with left:
        rf = st.number_input("Risk-free rate (%)", value=4.0) / 100
        beta = st.number_input("Beta", value=1.2)
        rm = st.number_input("Market return (%)", value=10.0) / 100
        equity = st.number_input(
            "Market value of equity ($M)", min_value=0.0, value=600.0
        )

    with right:
        debt = st.number_input(
            "Market value of debt ($M)", min_value=0.0, value=400.0
        )
        kd = st.number_input(
            "Cost of debt (%)", min_value=0.0, value=6.0
        ) / 100
        tax = st.slider("Tax rate (%)", 0, 50, 25) / 100
        cash = st.number_input(
            "Non-operating cash ($M)", min_value=0.0, value=50.0
        )

    st.subheader("Cash Flow Forecast")

    cols = st.columns(3)
    fcf = cols[0].number_input(
        "Year 1 unlevered FCF ($M)", min_value=0.01, value=100.0
    )
    growth = cols[1].slider(
        "Annual FCF growth (%)", -30, 40, 10
    ) / 100
    terminal = cols[2].slider(
        "Terminal growth (%)", -5.0, 8.0, 3.0, 0.25
    ) / 100

    years = st.slider("Forecast years", 1, 10, 5)

    try:
        ke = capm(rf, beta, rm)
        discount = wacc(equity, debt, ke, kd, tax)

        flows = [
            fcf * (1 + growth) ** i
            for i in range(years)
        ]

        result = dcf(flows, discount, terminal)
        ev = result["enterprise_value"]
        eq = equity_value(ev, debt, cash)

        cols = st.columns(4)
        cols[0].metric("CAPM", f"{ke:.2%}")
        cols[1].metric("WACC", f"{discount:.2%}")
        cols[2].metric("Enterprise Value", f"${ev:,.2f}M")
        cols[3].metric("Equity Value", f"${eq:,.2f}M")

        st.subheader("Projected Free Cash Flows")
        st.bar_chart({
            "Year": [str(i + 1) for i in range(years)],
            "FCF ($M)": flows
        }, x="Year", y="FCF ($M)")

        st.subheader("DCF Breakdown")
        st.write("PV of forecast cash flows:", money(
            result["pv_forecast_cash_flows"]
        ), "million")
        st.write("PV of terminal value:", money(
            result["pv_terminal_value"]
        ), "million")

        st.subheader("Valuation Sensitivity")
        rates = [
            discount + offset
            for offset in [-0.02, -0.01, 0, 0.01, 0.02]
        ]
        growth_rates = [
            terminal + offset
            for offset in [-0.01, -0.005, 0, 0.005, 0.01]
        ]

        sensitivity = sensitivity_analysis(
            flows, rates, growth_rates
        )

        rows = []
        for rate, values in zip(
            rates, sensitivity["enterprise_values"]
        ):
            row = {"WACC": f"{rate:.2%}"}
            for g, val in zip(growth_rates, values):
                row[f"Growth {g:.2%}"] = (
                    round(val, 2) if val is not None else None
                )
            rows.append(row)

        st.dataframe(rows, hide_index=True)
        st.caption(
            "Enterprise value in USD millions. "
            "Blank cells indicate invalid assumptions."
        )

    except ValueError as error:
        st.warning(str(error))


elif page == "AI Research":
    st.header("AI Financial Research Assistant")
    st.write(
        "Generate a source-grounded prompt for Claude using "
        "reported SEC financial data and calculated ratios."
    )

    report = st.session_state.get("report")

    if not report:
        st.info("Analyze a company on the Company Research page first.")

    else:
        company = report["company"]
        st.subheader(company["name"])

        prompt = SYSTEM_PROMPT + "\n\n" + make_prompt(report)

        st.text_area("Generated Research Prompt", prompt, height=450)

        st.download_button(
            "Download AI Research Prompt",
            prompt,
            file_name="financial_research_prompt.txt"
        )

        st.markdown("[Open Claude](https://claude.ai)")
        st.caption(
            "Paste the prompt into Claude. This website does not "
            "automatically make paid AI requests. Verify any AI output "
            "against the original filing."
        )


else:
    st.header("About FinAgent Lab")

    st.write(
        "FinAgent Lab is an open-source educational project "
        "exploring the intersection of finance, artificial "
        "intelligence, and financial technology."
    )

    st.subheader("Current Features")
    st.write("SEC EDGAR financial statement retrieval")
    st.write("Financial ratio analysis")
    st.write("CAPM, WACC and discounted cash flow valuation")
    st.write("Valuation sensitivity analysis")
    st.write("Source-grounded AI research prompts")

    st.subheader("Development")
    st.write("Built with Python and Streamlit.")
    st.write("Released under the MIT License.")

    st.markdown(
        "[View Source Code](https://github.com/ODP06/finagent-lab)"
    )
    st.markdown(
        "[Report an Issue](https://github.com/ODP06/finagent-lab/issues)"
    )

st.divider()
st.caption(
    "FinAgent Lab | Educational research only | "
    "Not investment advice"
)
