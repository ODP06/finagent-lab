"""Additional SEC metrics, conservative ratios and historical comparisons."""
from datetime import date, timedelta
from math import isfinite


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and isfinite(value)


def _fact(gaap, tags, end, accession, start=None):
    for tag in tags:
        values = {r['val'] for r in gaap.get(tag, {}).get('units', {}).get('USD', [])
                  if r.get('form') == '10-K' and r.get('end') == end
                  and r.get('accn') == accession and r.get('start') == start
                  and _number(r.get('val'))}
        if values:
            return {'value': values.pop(), 'tag': tag} if len(values) == 1 else None
    return None


def _value(item):
    return item['value'] if item is not None else None


def _debt(gaap, end, accession):
    # Prefer an explicit aggregate, otherwise use mutually exclusive components.
    total = _fact(gaap, ('LongTermDebtAndShortTermBorrowings',), end, accession)
    if total is not None:
        return total if total['value'] >= 0 else None
    current = _fact(gaap, ('DebtCurrent',), end, accession)
    if current is None:
        # A missing separate short-term balance is not presumed to be zero.
        short = _fact(gaap, ('ShortTermBorrowings',), end, accession)
        maturities = _fact(gaap, ('LongTermDebtCurrent',), end, accession)
        if short is not None and maturities is not None:
            current = {'value': short['value'] + maturities['value'],
                       'tag': short['tag'] + ' + ' + maturities['tag']}
    noncurrent = _fact(gaap, ('LongTermDebtNoncurrent',), end, accession)
    if current is None or noncurrent is None or min(current['value'], noncurrent['value']) < 0:
        return None
    return {'value': current['value'] + noncurrent['value'],
            'tag': current['tag'] + ' + ' + noncurrent['tag']}


def _balance(gaap, end, accession):
    return {
        'assets': _fact(gaap, ('Assets',), end, accession),
        'equity': _fact(gaap, ('StockholdersEquity',), end, accession),
        'cash': _fact(gaap, ('CashAndCashEquivalentsAtCarryingValue',), end, accession),
        'debt': _debt(gaap, end, accession),
    }


def _avg(a, b):
    return (a + b) / 2 if a is not None and b is not None else None


def _pct(a, b):
    return 100 * a / b if a is not None and b is not None and b > 0 else None


def invested_capital(balance):
    vals = [_value(balance[k]) for k in ('debt', 'equity', 'cash')]
    if any(v is None for v in vals) or vals[0] < 0 or vals[2] < 0:
        return None
    return vals[0] + vals[1] - vals[2]


def enrich_report(result, report, history, tax_rate=0.25):
    """Compute cash flows and ratios from the report's exact filing and period."""
    if not _number(tax_rate) or not 0 <= tax_rate <= 1:
        raise ValueError('Tax rate must be between 0 and 1.')
    gaap = result['facts'].get('facts', {}).get('us-gaap', {})
    end, start, acc = report['period_end'], report['period_start'], report['accession']
    ocf = _fact(gaap, ('NetCashProvidedByUsedInOperatingActivities',), end, acc, start)
    capex = _fact(gaap, ('PaymentsToAcquirePropertyPlantAndEquipment',), end, acc, start)
    if capex is not None and capex['value'] < 0:
        capex = None
    current = _balance(gaap, end, acc)
    # Match prior year-end exactly; prefer comparative balances in the same filing.
    prev_end = (date.fromisoformat(start) - timedelta(days=1)).isoformat()
    previous = _balance(gaap, prev_end, acc)
    previous_source = report['filing_url']
    if any(v is None for v in previous.values()):
        match = next((r for r in history if r['period_end'] == prev_end and r.get('filing_url')), None)
        if match:
            prev_acc = match['filing_url'].rsplit('/', 1)[-1].removesuffix('-index.htm')
            fallback = _balance(gaap, prev_end, prev_acc)
            if sum(v is not None for v in fallback.values()) > sum(v is not None for v in previous.values()):
                previous, previous_source = fallback, match['filing_url']
    f = report['financials']
    net = _value(f.get('net_income'))
    operating = _value(f.get('operating_income'))
    revenue = _value(f.get('revenue'))
    debt, equity = _value(current['debt']), _value(current['equity'])
    ocf_v, capex_v = _value(ocf), _value(capex)
    fcf = ocf_v - capex_v if ocf_v is not None and capex_v is not None else None
    avg_ic = _avg(invested_capital(current), invested_capital(previous))
    return {
        'cash_flow': {'operating_cash_flow': ocf, 'capital_expenditures': capex,
                      'free_cash_flow': fcf},
        'balance_inputs': current, 'prior_balance_inputs': previous,
        'prior_period_end': prev_end, 'prior_filing_url': previous_source,
        'ratios': {
            'roa_pct': _pct(net, _avg(_value(current['assets']), _value(previous['assets']))),
            'roe_pct': _pct(net, _avg(equity, _value(previous['equity']))),
            'debt_to_equity': debt / equity if debt is not None and equity is not None and equity > 0 else None,
            'roic_proxy_pct': _pct(operating * (1-tax_rate) if operating is not None else None, avg_ic),
            'fcf_margin_pct': _pct(fcf, revenue),
        },
        'assumed_tax_rate': tax_rate,
        'limitations': [
            'Free cash flow = operating cash flow minus reported PP&E purchases; not unlevered DCF cash flow.',
            'Debt uses explicit combined debt or supported current and noncurrent borrowing tags; incomplete debt stays unavailable. Lease treatment may differ.',
            'ROA and ROE use two year-end balances. ROIC is an educational proxy using assumed tax and average debt + equity - cash; not a standardized reported ratio.',
            'Only matching annual US GAAP USD facts are used; missing or conflicting tags remain unavailable.',
        ],
    }


def comparison_history(company_results, metric):
    """Long-form comparison data with actual fiscal end dates (no calendar alignment)."""
    if metric not in {'revenue', 'net_income', 'operating_income', 'total_assets', 'net_margin_pct', 'revenue_growth_pct'}:
        raise ValueError('Unsupported historical metric.')
    rows = []
    for report, history in company_results:
        for row in history:
            rows.append({'ticker': report['company']['ticker'], 'period_end': row['period_end'],
                         'value': row.get(metric), 'filing_url': row.get('filing_url')})
    return sorted(rows, key=lambda r: (r['period_end'], r['ticker']))
