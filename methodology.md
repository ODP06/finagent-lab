# Financial methodology

## Annual data

The SEC company facts API returns standardized XBRL facts grouped by unit and concept. FinAgent Lab selects supported annual USD 10-K facts with matching period and accession. Historical periods may be represented by later comparative filings; each row retains its actual filing source. Missing or conflicting values are left unavailable. Some tags, unusual fiscal periods, amended reports and non-US-GAAP data are unsupported.

## Core and expanded metrics

- Gross margin = (revenue - cost of goods sold) / revenue; operating and net margins = corresponding income / revenue. Current ratio = current assets / current liabilities.
- Operating cash flow uses `NetCashProvidedByUsedInOperatingActivities`; capital expenditures use `PaymentsToAcquirePropertyPlantAndEquipment`. Only matching annual period and filing are selected. Free cash flow (FCF) = OCF - reported PP&E purchases; FCF margin = FCF / revenue. Negative capex tags are left unavailable rather than assuming a sign convention.
- ROA = net income / average total assets; ROE = net income / average shareholders' equity. The prior balance must be the day immediately before the current fiscal start. The module prefers prior comparative balances in the same filing and may use a traceable previous filing instead. It never averages across a known gap.
- Debt/equity uses supported borrowing tags, not total liabilities. An explicit combined long-term debt and short-term borrowing tag is preferred; otherwise supported current and noncurrent components are combined. Missing components are not assumed zero. Lease and debt classifications can differ across issuers.
- ROIC proxy = operating income × (1 - assumed tax rate) / average invested capital, with invested capital = supported debt + equity - cash and cash equivalents. The dashboard assumes 25% tax; this is not the reported effective tax rate and is not a standardized company ROIC.
- Denominators must be positive. Percentages are presented in percentage points; current and debt/equity ratios are multiples.

## Historical comparisons

Growth uses contiguous annual reporting periods with positive prior revenue. The first displayed period has no computed growth. Multi-company charts use actual fiscal-end dates, not a common calendar year. Lines connect observed annual points; intermediate financial values are not measured. Compare industry and period differences carefully.

## Valuation and AI

CAPM, market-value WACC, year-end unlevered FCF discounting and Gordon-growth terminal value use user assumptions. Terminal growth must be less than WACC. Equity value is a simplified enterprise-value bridge. Reported FCF is not automatically unlevered cash flow. AI prompts carry reported evidence and limitations; optional tool calling only accesses approved, preloaded evidence and has a bounded request count. Neither prompts nor unit tests guarantee factual AI output.

## Sources

- SEC API documentation: https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- SEC developer resources: https://www.sec.gov/about/developer-resources
- Claude tool calling: https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
