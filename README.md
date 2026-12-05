# FinAgent Lab

[![Python Tests](https://github.com/ODP06/finagent-lab/actions/workflows/python-tests.yml/badge.svg)](https://github.com/ODP06/finagent-lab/actions/workflows/python-tests.yml)
![License](https://img.shields.io/badge/License-MIT-green)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)

Open-source financial research, valuation, and AI-assisted analytics.

## Live Application

[Launch FinAgent Lab](https://finagent-lab.streamlit.app/)

## Overview

FinAgent Lab is an open-source financial research platform designed to make financial analysis, company valuation, and artificial intelligence more accessible to students, independent researchers, and developers.

The project combines publicly available SEC financial data with transparent financial calculations and AI-assisted research workflows.

Its goal is to reduce the financial and technical barriers associated with traditional financial research platforms.

## Features

### Company Research

- Live SEC EDGAR financial data retrieval
- Company ticker and SEC CIK lookup
- Annual financial statement extraction
- Gross profit margin
- Operating margin
- Net profit margin
- Current ratio
- Original SEC filing references
- Downloadable JSON financial reports

### Valuation Lab

- Capital Asset Pricing Model (CAPM)
- Weighted Average Cost of Capital (WACC)
- Discounted Cash Flow (DCF) valuation
- Perpetual growth terminal value
- Enterprise value and equity value
- Interactive cash flow projections
- Valuation sensitivity analysis

Valuation calculations use user-supplied assumptions rather than automatically generated market forecasts.

### AI Financial Research

- Source-grounded financial research prompts
- Structured financial evidence for language models
- Missing data and limitation reporting
- Optional Claude API integration through the command line

The public dashboard generates research prompts that users can submit to Claude independently. Direct Claude API functionality is implemented but has not yet been validated with live API responses.

## Architecture

    SEC EDGAR API
          |
    Financial Statement Extraction
          |
    Financial Research Engine
          |
    Financial Ratio Analysis
          |
    Streamlit Dashboard
          |
    AI Research Workflow

The valuation engine operates independently using user-defined financial assumptions.

## Repository Structure

    finagent-lab/
    |
    |-- .github/workflows/
    |   |-- python-tests.yml
    |
    |-- docs/
    |   |-- live_validation.md
    |
    |-- src/
    |   |-- sec_edgar.py
    |   |-- financial_statements.py
    |   |-- ratios.py
    |   |-- research.py
    |   |-- valuation.py
    |   |-- research_agent.py
    |
    |-- tests/
    |   |-- test_ratios.py
    |   |-- test_sec_edgar.py
    |   |-- test_research.py
    |   |-- test_valuation.py
    |   |-- test_research_agent.py
    |
    |-- app.py
    |-- requirements.txt
    |-- LICENSE
    |-- README.md

## Getting Started

Clone the repository:

    git clone https://github.com/ODP06/finagent-lab.git
    cd finagent-lab

Install the application dependencies:

    python -m pip install -r requirements.txt

Run a financial research report:

    python -m src.research AAPL

Enter a valid SEC contact email when prompted.

Run the valuation example:

    python -m src.valuation

Generate an AI research prompt:

    python -m src.research_agent AAPL

Launch the dashboard locally:

    python -m streamlit run app.py

For live SEC access through the dashboard, configure the
SEC_CONTACT_EMAIL environment variable before launching.

Never commit personal contact information or API keys.

## Testing and Validation

FinAgent Lab currently includes 36 automated tests covering:

- Financial ratio calculations
- SEC company lookup
- Financial statement extraction
- Reporting period consistency
- Missing and invalid financial data
- CAPM, WACC and DCF valuation
- Valuation sensitivity analysis
- AI prompt construction and simulated API responses

Run the test suite:

    python -m unittest discover -s tests -v

GitHub Actions automatically runs the tests when changes
are made to the main branch.

## Live Financial Data Validation

FinAgent Lab was successfully tested against Apple's
2026 annual Form 10-K.

Nine extracted financial statement figures were compared
with the original filing, and four financial ratios
were verified.

[View the validation report](docs/live_validation.md)

Live company research was also successfully demonstrated
through the deployed Streamlit application.

Broader validation across companies and industries
remains an ongoing development objective.

## Development Roadmap

### Completed

- [x] Public GitHub repository
- [x] MIT open-source license
- [x] Financial ratio engine
- [x] SEC EDGAR integration
- [x] Annual financial statement extraction
- [x] Automated testing infrastructure
- [x] Integrated financial research engine
- [x] Live SEC data validation
- [x] CAPM, WACC and DCF valuation
- [x] Valuation sensitivity analysis
- [x] Source-grounded AI research prompts
- [x] Optional Claude API integration code
- [x] Streamlit dashboard deployment

### In Development and Planned

- [ ] Historical financial performance charts
- [ ] Multi-company financial comparisons
- [ ] Quarterly financial statement support
- [ ] Expanded financial metrics
- [ ] Comparable company valuation
- [ ] Live Claude API validation
- [ ] AI tool-calling capabilities
- [ ] AI output accuracy evaluation
- [ ] Downloadable PDF research reports
- [ ] Broader company and industry validation
- [ ] Automated dashboard testing
- [ ] Contributor documentation

## Technology Stack

- Python
- Streamlit
- SEC EDGAR API
- Anthropic Claude (optional API integration)
- Python unittest
- GitHub Actions

## Responsible AI

Financial calculations are performed by deterministic
Python functions rather than language models.

AI research prompts incorporate reported financial
figures, original filing references, and explicit
limitations.

AI-generated interpretations require independent
verification and should not replace original research.

## Limitations

- Currently supports selected annual US GAAP facts in USD.
- Amended filings and quarterly reports are not supported.
- Some companies may use unsupported accounting tags.
- Missing financial data is not treated as zero.
- SEC availability and request restrictions may affect
  live data retrieval.
- Valuation results depend on user-supplied assumptions.
- Automated tests do not guarantee AI output accuracy.

## Contributing

FinAgent Lab welcomes contributions involving financial
analysis, Python development, documentation, testing,
data validation, and responsible AI research.

[Submit an issue](https://github.com/ODP06/finagent-lab/issues)

## About the Maintainer

FinAgent Lab was founded by a finance student at the
University of Connecticut interested in financial
analytics, artificial intelligence, and emerging
financial technologies.

The project is an ongoing effort to combine financial
education with practical software development and
accessible open-source research tools.

## License

Released under the MIT License.

## Disclaimer

FinAgent Lab is intended for educational and research
purposes only. It does not provide investment
recommendations or professional financial advice.
