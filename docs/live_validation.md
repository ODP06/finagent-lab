# Live SEC EDGAR Validation

## Validation Overview

Date: December 5, 2026
Company: Apple Inc. (AAPL)
Python version: 3.14.10
Operating system: Windows
Filing type: 10-K
Fiscal year ended: September 26, 2026
Filing date: November 3, 2026

## Reproduction

From the repository root, run:

    python -m src.research AAPL

Enter a valid SEC contact email when prompted.

## Validation Results

All nine extracted financial figures were compared
against Apple's official consolidated financial
statements.

| Metric | Reported USD |
|---|---:|
| Revenue | 478834000000 |
| Net income | 132175000000 |
| Operating income | 158063000000 |
| Cost of goods sold | 245232000000 |
| Total assets | 404548000000 |
| Total liabilities | 292455000000 |
| Shareholders' equity | 112093000000 |
| Current assets | 173857000000 |
| Current liabilities | 169915000000 |

## Calculated Financial Ratios

- Gross profit margin: 48.79%
- Operating margin: 33.01%
- Net profit margin: 27.60%
- Current ratio: 1.0232

All four calculated ratios were verified using
the reported financial figures.

## Original Sources

SEC Company Facts API:

https://data.sec.gov/api/xbrl/companyfacts/CIK0000320193.json

Original SEC filing:

https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/0000320193-26-000026-index.htm

## Conclusion

FinAgent Lab successfully retrieved live financial
data, selected the annual reporting period,
extracted financial statement metrics, calculated
financial ratios, and generated traceable source links.

This validation demonstrates successful end-to-end
operation for Apple Inc. Further testing across
companies and industries is needed to evaluate
broader compatibility.

The results represent a historical validation
snapshot. Future executions may retrieve newer
annual financial statements.
