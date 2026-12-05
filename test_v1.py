import unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock
from src.advanced import enrich_report, comparison_history
from src.pdf_report import make_pdf
from src.tool_agent import run_agent

ACC='0000000123-26-000001'


def fixture(ticker='DEMO'):
    tags={}
    def add(tag,val,end='2025-12-31',start=None,acc=ACC,form='10-K'):
        row={'val':val,'end':end,'filed':'2026-02-01','accn':acc,'form':form}
        if start: row['start']=start
        tags.setdefault(tag,{'units':{'USD':[]}})['units']['USD'].append(row)
    flows={'Revenues':1000,'NetIncomeLoss':100,'OperatingIncomeLoss':200,'CostOfRevenue':600,'NetCashProvidedByUsedInOperatingActivities':180,'PaymentsToAcquirePropertyPlantAndEquipment':50}
    for tag,val in flows.items(): add(tag,val,start='2025-01-01')
    for tag,val,prior in [('Assets',2000,1800),('StockholdersEquity',1000,800),('CashAndCashEquivalentsAtCarryingValue',100,80),('DebtCurrent',100,80),('LongTermDebtNoncurrent',400,320),('AssetsCurrent',500,450),('LiabilitiesCurrent',250,225),('Liabilities',1000,1000)]:
        add(tag,val);add(tag,prior,end='2024-12-31')
    # Comparative prior annual flows in the current filing.
    for tag,val in [('Revenues',800),('NetIncomeLoss',80),('OperatingIncomeLoss',160)]: add(tag,val,end='2024-12-31',start='2024-01-01')
    return {'company':{'ticker':ticker,'name':ticker+' Inc.','cik':'0000000123'},'source':'https://data.sec.gov/example','facts':{'facts':{'us-gaap':tags}}}


def report_fixture(ticker='DEMO'):
    return {'company':{'ticker':ticker,'name':ticker+' Inc.','cik':'0000000123'},'period_start':'2025-01-01','period_end':'2025-12-31','currency':'USD','filed':'2026-02-01','form':'10-K','accession':ACC,'source':'https://data.sec.gov/example','filing_url':'https://www.sec.gov/Archives/edgar/data/123/000000012326000001/'+ACC+'-index.htm','financials':{'revenue':{'value':1000,'tag':'Revenues'},'net_income':{'value':100,'tag':'NetIncomeLoss'},'operating_income':{'value':200,'tag':'OperatingIncomeLoss'}},'ratios':{'net_margin_pct':10},'limitations':['Annual data only.']}


class TestV1(unittest.TestCase):
    def test_cash_flows(self):
        x=enrich_report(fixture(),report_fixture(),[])
        self.assertEqual(x['cash_flow']['free_cash_flow'],130)
        self.assertEqual(x['ratios']['fcf_margin_pct'],13)
    def test_return_ratios(self):
        x=enrich_report(fixture(),report_fixture(),[])['ratios']
        self.assertAlmostEqual(x['roa_pct'],100/1900*100)
        self.assertAlmostEqual(x['roe_pct'],100/900*100)
        self.assertAlmostEqual(x['roic_proxy_pct'],150/1260*100)
        self.assertEqual(x['debt_to_equity'],.5)
    def test_missing_debt_not_liabilities(self):
        raw=fixture(); del raw['facts']['facts']['us-gaap']['DebtCurrent']
        x=enrich_report(raw,report_fixture(),[])
        self.assertIsNone(x['ratios']['debt_to_equity']);self.assertIsNone(x['ratios']['roic_proxy_pct'])
    def test_missing_capex(self):
        raw=fixture();del raw['facts']['facts']['us-gaap']['PaymentsToAcquirePropertyPlantAndEquipment']
        self.assertIsNone(enrich_report(raw,report_fixture(),[])['cash_flow']['free_cash_flow'])
    def test_conflicting_cash_flow(self):
        raw=fixture(); rows=raw['facts']['facts']['us-gaap']['NetCashProvidedByUsedInOperatingActivities']['units']['USD'];rows.append(dict(rows[0],val=999))
        self.assertIsNone(enrich_report(raw,report_fixture(),[])['cash_flow']['operating_cash_flow'])
    def test_quarter_not_annual(self):
        raw=fixture();rows=raw['facts']['facts']['us-gaap']['NetCashProvidedByUsedInOperatingActivities']['units']['USD'];rows[0]['start']='2025-10-01'
        self.assertIsNone(enrich_report(raw,report_fixture(),[])['cash_flow']['operating_cash_flow'])
    def test_missing_prior(self):
        raw=fixture();tags=raw['facts']['facts']['us-gaap']
        for tag in tags.values(): tag['units']['USD'][:]=[r for r in tag['units']['USD'] if r['end']=='2025-12-31']
        self.assertIsNone(enrich_report(raw,report_fixture(),[])['ratios']['roe_pct'])
    def test_tax_validation(self):
        with self.assertRaises(ValueError): enrich_report(fixture(),report_fixture(),[],1.5)
    def test_history_preserves_dates_and_missing(self):
        rows=comparison_history([(report_fixture('A'),[{'period_end':'2025-12-31','revenue':100}]),(report_fixture('B'),[{'period_end':'2025-06-30'}])],'revenue')
        self.assertEqual(rows[0]['ticker'],'B');self.assertIsNone(rows[0]['value']);self.assertEqual(rows[1]['value'],100)
    def test_pdf(self):
        r=report_fixture();e=enrich_report(fixture(),r,[]);pdf=make_pdf(r,[],e)
        self.assertTrue(pdf.startswith(b'%PDF-'));self.assertGreater(len(pdf),1000)
    def test_tool_call(self):
        client=Mock();client.messages.create.side_effect=[NS(stop_reason='tool_use',content=[NS(type='tool_use',name='get_financial_evidence',input={'ticker':'A'},id='1')]),NS(stop_reason='end_turn',content=[NS(type='text',text='Summary')])]
        self.assertEqual(run_agent(client,'model','Compare',{'A':{'revenue':100}}),'Summary')
        self.assertIn('100',client.messages.create.call_args.kwargs['messages'][-1]['content'][0]['content'])
    def test_tool_rejects_unknown_ticker(self):
        client=Mock();client.messages.create.side_effect=[NS(stop_reason='tool_use',content=[NS(type='tool_use',name='get_financial_evidence',input={'ticker':'OTHER'},id='1')]),NS(stop_reason='end_turn',content=[NS(type='text',text='Unavailable')])]
        run_agent(client,'model','Compare',{'A':{}})
        self.assertTrue(client.messages.create.call_args.kwargs['messages'][-1]['content'][0]['is_error'])
    def test_agent_turn_limit(self):
        client=Mock();client.messages.create.return_value=NS(stop_reason='tool_use',content=[NS(type='tool_use',name='get_financial_evidence',input={'ticker':'A'},id='1')])
        with self.assertRaises(ValueError): run_agent(client,'model','Compare',{'A':{}},max_turns=2)
        self.assertEqual(client.messages.create.call_count,2)

if __name__=='__main__': unittest.main()
