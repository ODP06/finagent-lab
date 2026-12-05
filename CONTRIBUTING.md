# Contributing to FinAgent Lab

Contributions are welcome, including financial accuracy checks, documentation, accessibility, reproducible bug reports, and tests.

1. Open an issue describing the problem, expected behavior and relevant ticker/fiscal period. For financial discrepancies, include the original SEC filing URL and XBRL tag. Remove contact information and credentials from screenshots or logs.
2. Fork the repository and create a descriptive branch. Install dependencies using the README instructions.
3. Make a focused change. Add or update automated tests. Use fictional SEC fixtures rather than live requests in CI.
4. Run `python -m unittest discover -s tests -v`. Check the dashboard locally when changing the UI.
5. Submit a pull request explaining the change, verification performed, assumptions and known limitations. Do not claim validation that was not performed.

Financial values must preserve currency, periods and source evidence; never substitute zero for missing data. AI-generated code or analysis should be reviewed by the contributor. Do not commit credentials, private data or copyrighted datasets without permission. Be respectful and constructive in discussion.
