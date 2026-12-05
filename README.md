# FinAgent Lab v1.0

[![Python Tests](https://github.com/ODP06/finagent-lab/actions/workflows/python-tests.yml/badge.svg)](https://github.com/ODP06/finagent-lab/actions/workflows/python-tests.yml) ![License](https://img.shields.io/badge/License-MIT-green)

Open-source financial research, valuation and AI-assisted analytics for students and independent researchers.

**[Launch the public application](https://finagent-lab.streamlit.app/)**

## Features

- Company Research: annual SEC EDGAR financial statements, profitability and liquidity ratios, cash flows, additional returns and leverage metrics, five-period historical charts, original filing sources, JSON and PDF research reports.
- Company Comparison: compare two to five tickers, latest annual metrics and historical trends, fiscal-period warnings, JSON export.
- Valuation Lab: educational CAPM, WACC, DCF, equity value and sensitivity calculations with user-supplied assumptions.
- AI Research: free single-company and comparison prompts grounded in reported facts. Optional Claude command-line API integration, including bounded tool calling over preloaded financial evidence. The public site makes no paid AI calls.

## Getting started

Use the hosted application or clone the repository. Python 3.12 is the CI target.

```bash
git clone https://github.com/ODP06/finagent-lab.git
cd finagent-lab
python -m pip install -r requirements.txt
```

For Windows Command Prompt, configure an identifying SEC contact address locally:

```cmd
set SEC_CONTACT_EMAIL=your-email@example.com
python -m streamlit run app.py
```

For macOS/Linux:

```bash
export SEC_CONTACT_EMAIL=your-email@example.com
python -m streamlit run app.py
```

On Streamlit Community Cloud, set `SEC_CONTACT_EMAIL` in the app's private secrets. Never commit a real address or API key to the repository.

Other commands:

```bash
python -m src.research AAPL
python -m src.valuation
python -m src.research_agent AAPL
python -m unittest discover -s tests -v
```

For optional paid Claude API mode, install `anthropic` separately and configure `ANTHROPIC_API_KEY` privately. Model availability depends on your account; specify an available model with `--model` if needed.

```bash
python -m pip install anthropic
python -m src.tool_agent AAPL MSFT --question "Compare profitability and cash flow."
```

The agent requests confirmation before making up to four billed API calls. A Claude subscription is not an API credit balance. Live Claude responses have not been validated.

## Project layout

```text
app.py                         Streamlit dashboard
src/sec_edgar.py                SEC client
src/financial_statements.py     Annual fact selection
src/ratios.py                   Core calculations
src/research.py                 Traceable company reports
src/history.py                  Historical analysis
src/comparison.py               Company comparisons
src/valuation.py                Valuation tools
src/advanced.py                 Cash flow and additional ratios
src/pdf_report.py               PDF generation
src/research_agent.py           Prompt and optional single-call agent
src/tool_agent.py               Optional bounded tool-calling agent
tests/                          Unit and mocked dashboard tests
docs/                           Validation and methodology
.github/workflows/              Continuous integration
```

## Testing and validation

The previous version passed 52 GitHub Actions tests. The v1.0 package adds 13 backend tests and five Streamlit integration tests; the new CI workflow installs app dependencies and runs the entire suite. The live dashboard and optional Claude API require separate validation. See the CI badge for actual results, not an assumed test count.

The earlier local and hosted Apple research path was validated with real SEC data; see [live validation](docs/live_validation.md). Broader company and new-feature validation remain necessary. See [methodology](docs/methodology.md) and [release notes](docs/release_notes.md).

## Limitations

Selected annual Form 10-K, US GAAP, USD facts only. Missing or conflicting data are not zero. Historical figures may be comparative values in subsequent filings. Different fiscal years and industries are not directly comparable. Cash flow and debt depend on supported tags. ROIC is a simplified educational proxy using a 25% assumed tax rate. DCF uses independently supplied unlevered FCF assumptions; reported operating cash flow less capex is not automatically unlevered FCF. AI output can be wrong and needs source verification. SEC availability and access restrictions may affect retrieval.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for reproducible issues, development and test guidance. This is an independent early-stage project founded by a finance student at the University of Connecticut. No external adoption or contribution statistics are claimed.

## License and disclaimer

MIT License. Educational research only, not investment advice. This project is not affiliated with the SEC, Streamlit or Anthropic.
