# FinAgent Lab v1.0 — release candidate

This consolidated update adds cash-flow analysis, expanded ratios, historical comparisons, PDF export, a redesigned dashboard, multi-company AI prompts, optional bounded Claude tool calling, contributor guidance, and application-level tests.

The existing 52-test baseline passed on GitHub before this update. The package adds 13 backend and five mocked Streamlit tests (70 expected total). New CI results and live deployment validation are required before describing the entire release as verified. The optional paid Claude API workflow has mock tests but has not been tested with real API responses.

## Release acceptance checks

- CI completes with all tests passing (including dashboard tests, not skipped).
- Company Research: AAPL displays annual financials, cash flow, ratios and charts; export PDF and JSON and inspect them.
- Comparison: AAPL, MSFT, NVDA returns results or explicit unavailable tickers; fiscal-period warning and historical charts appear.
- Valuation: default WACC is 8.52%; invalid terminal growth is rejected.
- AI Research: both evidence sources generate prompts with SEC links; no paid request is made by the website.
- Open the public site in a private browser window.

Once these checks pass, the maintainer may create a GitHub release tagged `v1.0.0`. No user-base, external contributor or API validation claims are implied by this release.
