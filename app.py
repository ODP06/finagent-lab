"""FinAgent Lab v1.0 — public educational financial research dashboard."""
import json
import os
import re
from threading import Lock
from urllib.error import URLError

import pandas as pd
import streamlit as st
from src.sec_edgar import get_company_facts
from src.research import build_report
from src.history import build_history
from src.comparison import build_comparison
from src.advanced import enrich_report, comparison_history
from src.pdf_report import make_pdf
from src.research_agent import SYSTEM_PROMPT, make_prompt
from src.valuation import capm, wacc, dcf, equity_value, sensitivity_analysis

st.set_page_config(page_title='FinAgent Lab', page_icon='📊', layout='wide')

@st.cache_resource
def request_lock():
    return Lock()

@st.cache_data(ttl=3600, max_entries=100, show_spinner=False)
def load_company(ticker, _email):
    with request_lock():
        raw = get_company_facts(ticker, _email)
    report, history = build_report(raw), build_history(raw)
    return report, history, enrich_report(raw, report, history)


def money(v):
    if v is None:
        return 'N/A'
    for divisor, suffix in [(1e12,'T'),(1e9,'B'),(1e6,'M'),(1e3,'K')]:
        if abs(v) >= divisor:
            return f'${v/divisor:,.2f}{suffix}'
    return f'${v:,.2f}'


def ratio(v, suffix='%'):
    return 'N/A' if v is None else f'{v:.2f}{suffix}'


def val(report, key):
    item = report['financials'].get(key)
    return item['value'] if item is not None else None


def json_text(data):
    return json.dumps(data, indent=2, allow_nan=False)


def chart(rows, x, columns, label, kind='bar'):
    frame = pd.DataFrame(rows)
    if frame.empty:
        st.info('No supported data available.')
        return
    cols = [c for c in columns if c in frame and frame[c].notna().any()]
    if not cols:
        st.info('No supported data available.')
        return
    for c in cols:
        frame[c] = pd.to_numeric(frame[c], errors='coerce')
    if kind == 'line':
        st.line_chart(frame, x=x, y=cols, y_label=label)
    else:
        st.bar_chart(frame, x=x, y=cols, y_label=label, stack=False)


def source_list(report, history, extra):
    st.markdown(f"[Original 10-K filing]({report['filing_url']}) · [SEC company facts]({report['source']})")
    with st.expander('Historical and ratio sources / limitations'):
        st.write('Prior balance date:', extra['prior_period_end'])
        st.markdown(f"[Prior balance source]({extra['prior_filing_url']})")
        for row in history:
            if row.get('filing_url'):
                st.markdown(f"[{row['period_end']}]({row['filing_url']})")
            else:
                st.write(row['period_end'], row.get('error', 'Unavailable'))
        for item in report['limitations'] + extra['limitations']:
            st.write(item)


def history_view(history):
    st.subheader('Historical Financial Performance')
    st.caption('Up to five annual reporting periods. Monetary chart values in USD billions.')
    if history:
        a,b = st.columns(2)
        a.metric('Latest annual revenue growth', ratio(history[-1].get('revenue_growth_pct')))
        b.metric('Latest net profit margin', ratio(history[-1].get('net_margin_pct')))
    rows = []
    for r in history:
        row = {'Fiscal period end':r['period_end']}
        for key, title in [('revenue','Revenue'),('net_income','Net income'),('operating_income','Operating income'),('total_assets','Total assets')]:
            row[title] = r[key]/1e9 if r.get(key) is not None else None
        row['Revenue growth (%)'] = r.get('revenue_growth_pct')
        row['Net margin (%)'] = r.get('net_margin_pct')
        rows.append(row)
    if not rows:
        st.info('Historical data unavailable.')
        return
    chart(rows,'Fiscal period end',['Revenue','Net income','Operating income'],'USD billions','line')
    chart(rows,'Fiscal period end',['Total assets'],'USD billions','line')
    chart(rows,'Fiscal period end',['Revenue growth (%)','Net margin (%)'],'Percent')
    st.dataframe(rows,hide_index=True)


st.title('FinAgent Lab')
st.caption('Open-source financial intelligence | SEC EDGAR • valuation • AI-assisted research | v1.0')
page = st.sidebar.radio('Navigation',['Company Research','Company Comparison','Valuation Lab','AI Research','About'],key='navigation')
st.sidebar.divider()
st.sidebar.markdown('[Source code](https://github.com/ODP06/finagent-lab) · [Report an issue](https://github.com/ODP06/finagent-lab/issues)')
st.sidebar.caption('Educational purposes only. No investment recommendations.')
email = os.environ.get('SEC_CONTACT_EMAIL','')

if page == 'Company Research':
    st.header('Company Research')
    with st.form('company_search'):
        ticker = st.text_input('Company ticker','AAPL').strip().upper()
        submitted = st.form_submit_button('Analyze Company',type='primary')
    if submitted:
        st.session_state.pop('company_v1',None)
        if not re.fullmatch(r'[A-Z0-9.-]{1,15}',ticker):
            st.error('Enter a valid ticker.')
        elif not email:
            st.warning('The app operator must configure SEC_CONTACT_EMAIL.')
        else:
            try:
                with st.spinner('Retrieving SEC evidence...'):
                    st.session_state.company_v1 = load_company(ticker,email)
            except (URLError,TimeoutError,ValueError):
                st.error('Unable to retrieve a supported annual SEC report. Check the ticker or try again later.')
    saved = st.session_state.get('company_v1')
    if saved:
        report, history, extra = saved
        st.subheader(f"{report['company']['name']} ({report['company']['ticker']})")
        st.caption(f"{report['period_start']} – {report['period_end']} | USD | Form 10-K | filed {report['filed']}")
        for col,(label,key) in zip(st.columns(4),[('Revenue','revenue'),('Net income','net_income'),('Assets','total_assets'),('Operating income','operating_income')]):
            col.metric(label,money(val(report,key)))
        tabs = st.tabs(['Statements','Ratios & cash flow','Historical performance','Sources & exports'])
        with tabs[0]:
            st.dataframe([{'Metric':k.replace('_',' ').title(),'Reported USD':v['value'] if v else None,'SEC tag':v['tag'] if v else 'Unavailable'} for k,v in report['financials'].items()],hide_index=True)
        with tabs[1]:
            for col,(label,key,suffix) in zip(st.columns(4),[('Gross margin','gross_margin_pct','%'),('Operating margin','operating_margin_pct','%'),('Net margin','net_margin_pct','%'),('Current ratio','current_ratio','x')]):
                col.metric(label,ratio(report['ratios'].get(key),suffix))
            cf = extra['cash_flow']
            for col,(label,key) in zip(st.columns(3),[('Operating cash flow','operating_cash_flow'),('Capital expenditures','capital_expenditures'),('Free cash flow','free_cash_flow')]):
                item=cf[key]; col.metric(label,money(item['value'] if isinstance(item,dict) else item))
            chart([{'Metric':label,'USD billions':(cf[key]['value'] if isinstance(cf[key],dict) else cf[key])/1e9 if cf[key] is not None else None} for label,key in [('OCF','operating_cash_flow'),('Capex','capital_expenditures'),('FCF','free_cash_flow')]],'Metric',['USD billions'],'USD billions')
            for col,(label,key,suffix) in zip(st.columns(4),[('ROA','roa_pct','%'),('ROE','roe_pct','%'),('Debt / equity','debt_to_equity','x'),('FCF margin','fcf_margin_pct','%')]):
                col.metric(label,ratio(extra['ratios'][key],suffix))
            st.metric('ROIC proxy (25% assumed tax)',ratio(extra['ratios']['roic_proxy_pct']))
            st.caption('ROA/ROE use average year-end balances. Debt uses supported borrowing tags, not total liabilities. FCF is OCF less PP&E purchases; it is not automatically unlevered DCF cash flow.')
            with st.expander('Cash flow and debt input tags'):
                st.json({'cash_flow':cf,'balance_inputs':extra['balance_inputs'],'prior_balance_inputs':extra['prior_balance_inputs']})
        with tabs[2]:
            history_view(history)
        with tabs[3]:
            source_list(report,history,extra)
            ticker=report['company']['ticker']
            st.download_button('Download PDF research report',make_pdf(report,history,extra),file_name=f'{ticker}_research.pdf',mime='application/pdf')
            st.download_button('Download complete JSON',json_text({'report':report,'history':history,'additional':extra}),file_name=f'{ticker}_research.json',mime='application/json')

elif page == 'Company Comparison':
    st.header('Company Comparison Lab')
    with st.form('comparison_search'):
        entered=st.text_input('Enter 2 to 5 tickers separated by commas','AAPL, MSFT, NVDA')
        submitted=st.form_submit_button('Compare Companies',type='primary')
    if submitted:
        st.session_state.pop('comparison_v1',None)
        tickers=list(dict.fromkeys(t.strip().upper() for t in entered.split(',') if t.strip()))
        if not 2 <= len(tickers) <= 5 or not all(re.fullmatch(r'[A-Z0-9.-]{1,15}',t) for t in tickers):
            st.error('Enter 2 to 5 distinct valid tickers.')
        elif not email:
            st.warning('SEC contact configuration is unavailable.')
        else:
            results=[]; failed=[]
            with st.spinner('Retrieving company evidence...'):
                for t in tickers:
                    try:
                        results.append(load_company(t,email))
                    except (URLError,TimeoutError,ValueError):
                        failed.append(t)
            try:
                comp=build_comparison([(r,h) for r,h,e in results])
                st.session_state.comparison_v1=(comp,results,failed)
            except ValueError as exc:
                st.error(str(exc))
                if failed: st.warning('Unavailable: '+', '.join(failed))
    saved=st.session_state.get('comparison_v1')
    if saved:
        comp,results,failed=saved
        companies=comp['companies']
        if failed: st.warning('Excluded: '+', '.join(failed))
        if comp['different_reporting_periods']: st.warning('Fiscal reporting periods differ. Comparisons are not calendar-aligned.')
        extras={r['company']['ticker']:e for r,h,e in results}
        table=[]
        for label,key,formatter in [('Fiscal period end','period_end',str),('Revenue','revenue',money),('Net income','net_income',money),('Operating income','operating_income',money),('Total assets','total_assets',money),('Total liabilities','total_liabilities',money),('Equity','shareholders_equity',money),('Gross margin','gross_margin_pct',ratio),('Operating margin','operating_margin_pct',ratio),('Net margin','net_margin_pct',ratio),('Revenue growth','revenue_growth_pct',ratio),('Current ratio','current_ratio',lambda v:ratio(v,'x'))]:
            table.append({'Metric':label,**{c['ticker']:formatter(c.get(key)) for c in companies}})
        for label,key in [('ROA','roa_pct'),('ROE','roe_pct'),('Debt / equity','debt_to_equity'),('ROIC proxy (25% assumed tax)','roic_proxy_pct'),('FCF margin','fcf_margin_pct')]:
            table.append({'Metric':label,**{t:ratio(e['ratios'][key],'x' if key=='debt_to_equity' else '%') for t,e in extras.items()}})
        table.append({'Metric':'Free cash flow',**{t:money(e['cash_flow']['free_cash_flow']) for t,e in extras.items()}})
        st.dataframe(table,hide_index=True)
        chart([{'Ticker':c['ticker'],'Revenue':c['revenue']/1e9 if c['revenue'] is not None else None,'Net income':c['net_income']/1e9 if c['net_income'] is not None else None} for c in companies],'Ticker',['Revenue','Net income'],'USD billions')
        chart([{'Ticker':c['ticker'],'Gross margin':c['gross_margin_pct'],'Operating margin':c['operating_margin_pct'],'Net margin':c['net_margin_pct']} for c in companies],'Ticker',['Gross margin','Operating margin','Net margin'],'Percent')
        chart([{'Ticker':c['ticker'],'Revenue growth':c['revenue_growth_pct']} for c in companies],'Ticker',['Revenue growth'],'Percent')
        chart([{'Ticker':c['ticker'],'Current ratio':c['current_ratio']} for c in companies],'Ticker',['Current ratio'],'Times')
        st.subheader('Historical Company Comparison')
        metric=st.selectbox('Historical metric',['revenue','net_income','operating_income','total_assets','net_margin_pct','revenue_growth_pct'],format_func=lambda k:k.replace('_',' ').title())
        long=comparison_history([(r,h) for r,h,e in results],metric)
        if any(r['value'] is not None for r in long):
            frame=pd.DataFrame(long)
            if not metric.endswith('_pct'): frame['value']=frame['value']/1e9
            # Each company's actual dates are distinct; draw separate series with numeric values and real dates.
            frame['period_end']=pd.to_datetime(frame['period_end'])
            st.line_chart(frame,x='period_end',y='value',color='ticker',y_label='Percent' if metric.endswith('_pct') else 'USD billions')
        else: st.info('No supported historical values.')
        st.caption('Actual fiscal period ends; no forced alignment or interpolation of financial figures.')
        st.dataframe(long,hide_index=True)
        for c in companies: st.markdown(f"[{c['ticker']} original filing]({c['filing_url']}) — {c['period_start']} to {c['period_end']}")
        with st.expander('Comparison limitations'):
            for limitation in comp['limitations']+results[0][2]['limitations']: st.write(limitation)
        st.download_button('Download comparison JSON',json_text({'comparison':comp,'history':[{ 'ticker':r['company']['ticker'],'periods':h} for r,h,e in results],'additional':extras,'excluded':failed}),file_name='company_comparison.json',mime='application/json')

elif page == 'Valuation Lab':
    st.header('Valuation Lab')
    st.caption('User-supplied assumptions, USD millions. Not a live market valuation.')
    a,b=st.columns(2)
    with a:
        rf=st.number_input('Risk-free rate (%)',0.0,20.0,4.0)/100
        beta=st.number_input('Beta',-2.0,5.0,1.2)
        rm=st.number_input('Expected market return (%)',-20.0,40.0,10.0)/100
        equity=st.number_input('Market equity ($M)',min_value=0.0,value=600.0)
    with b:
        debt=st.number_input('Debt ($M)',min_value=0.0,value=400.0)
        kd=st.number_input('Cost of debt (%)',0.0,40.0,6.0)/100
        tax=st.slider('Tax rate (%)',0,50,25)/100
        cash=st.number_input('Non-operating cash ($M)',min_value=0.0,value=50.0)
    fcf=st.number_input('Year 1 unlevered FCF ($M)',min_value=0.01,value=100.0)
    growth=st.slider('Forecast annual FCF growth (%)',-30,40,10)/100
    terminal=st.slider('Terminal growth (%)',-5.0,8.0,3.0,0.25)/100
    years=st.slider('Forecast years',1,10,5)
    try:
        ke=capm(rf,beta,rm); discount=wacc(equity,debt,ke,kd,tax)
        flows=[fcf*(1+growth)**i for i in range(years)]
        result=dcf(flows,discount,terminal); ev=result['enterprise_value']
        for col,(label,value) in zip(st.columns(4),[('CAPM',f'{ke:.2%}'),('WACC',f'{discount:.2%}'),('Enterprise value',f'${ev:,.2f}M'),('Equity value',f'${equity_value(ev,debt,cash):,.2f}M')]): col.metric(label,value)
        chart([{'Year':i+1,'FCF':v} for i,v in enumerate(flows)],'Year',['FCF'],'USD millions')
        st.write('PV of forecast cash flows:',f"${result['pv_forecast_cash_flows']:,.2f}M")
        st.write('PV of terminal value:',f"${result['pv_terminal_value']:,.2f}M")
        rates=[discount+i for i in [-.02,-.01,0,.01,.02]]; gs=[terminal+i for i in [-.01,-.005,0,.005,.01]]
        sensitivity=sensitivity_analysis(flows,rates,gs)
        st.subheader('Enterprise Value Sensitivity ($M)')
        st.dataframe([{'WACC':f'{r:.2%}',**{f'{g:.2%}':round(v,2) if v is not None else None for g,v in zip(gs,vs)}} for r,vs in zip(rates,sensitivity['enterprise_values'])],hide_index=True)
    except ValueError as exc: st.warning(str(exc))

elif page == 'AI Research':
    st.header('AI Financial Research Assistant')
    st.caption('Free prompt generation; no paid AI requests from this site. Verify model output against filings.')
    mode=st.radio('Evidence source',['Single company','Company comparison'])
    selected=st.session_state.get('company_v1' if mode=='Single company' else 'comparison_v1')
    if not selected: st.info('Run the corresponding research page first.')
    else:
        if mode=='Single company':
            r,h,e=selected
            evidence={'report':r,'history':h,'additional':e}
            prompt=SYSTEM_PROMPT+'\n\n'+make_prompt(r)+'\n\nAdditional evidence:\n'+json_text({'history':h,'additional':e})
        else:
            comp,results,failed=selected
            evidence={'comparison':comp,'evidence':[{'report':r,'history':h,'additional':e} for r,h,e in results],'excluded':failed}
            prompt=SYSTEM_PROMPT+'\nCompare the supplied companies, identify differences in fiscal dates and missing values, cite original SEC filings, and list follow-up research questions.\n'+json_text(evidence)
        st.code(prompt,language='text')
        st.download_button('Download AI research prompt',prompt,file_name='financial_research_prompt.txt')
        st.markdown('[Open Claude](https://claude.ai)')
        st.caption('Optional bounded Claude tool-calling CLI is documented in the repository; live API output is not yet validated.')

else:
    st.header('About FinAgent Lab')
    st.write('MIT-licensed educational project combining reported SEC data, transparent Python calculations and AI-assisted research workflows.')
    st.markdown('[README and setup instructions](https://github.com/ODP06/finagent-lab#readme)')
    st.markdown('[Live validation](https://github.com/ODP06/finagent-lab/blob/main/docs/live_validation.md)')
    st.write('Annual US GAAP USD data only. Missing values stay unavailable. Historical comparisons may use later comparative filings. Valuations are assumption-based, and AI interpretations require human verification.')

st.divider()
st.caption('FinAgent Lab v1.0 | Educational research only | Not investment advice')
