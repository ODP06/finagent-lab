"""Generate a readable, paginated PDF from local structured research evidence."""
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def _fmt(value, suffix=''):
    return 'N/A' if value is None else f'{value:,.2f}{suffix}'


def make_pdf(report, history, extra):
    buf = BytesIO()
    styles = getSampleStyleSheet()
    styles['BodyText'].fontSize = 9
    styles['BodyText'].leading = 13
    p = lambda s: Paragraph(escape(str(s)), styles['BodyText'])
    story = [Paragraph('FinAgent Lab | Financial research', styles['Title']),
             p(f"{report['company']['name']} ({report['company']['ticker']})"),
             p(f"Fiscal period {report['period_start']} to {report['period_end']} | USD | {report['form']}"), Spacer(1, 10)]

    def table(title, rows, widths):
        story.append(Paragraph(title, styles['Heading2']))
        t = Table([[p(cell) for cell in row] for row in rows], colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND', (0,0),(-1,0), colors.HexColor('#DCE9EE')),
                               ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F2F5F7')]),
                               ('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
        story.extend([t, Spacer(1, 9)])

    table('Reported annual financials (USD)', [['Metric','Value','SEC tag']] + [
        [k.replace('_',' ').title(), _fmt(v['value']) if v else 'N/A', v['tag'] if v else 'N/A']
        for k,v in report['financials'].items()], [140,130,198])
    table('Ratios and cash flow', [['Metric','Value']] + [
        [k.replace('_',' ').title(), _fmt(v, '%' if k.endswith('_pct') else 'x')]
        for k,v in {**report['ratios'], **extra['ratios']}.items()] + [
        [k.replace('_',' ').title()+' (USD)', _fmt(v['value'] if isinstance(v,dict) else v)]
        for k,v in extra['cash_flow'].items()], [260,208])
    table('Historical performance (USD billions)', [['Period end','Revenue','Net income','Growth %']] + [
        [r['period_end'],_fmt(r['revenue']/1e9 if r.get('revenue') is not None else None),
         _fmt(r['net_income']/1e9 if r.get('net_income') is not None else None),_fmt(r.get('revenue_growth_pct'))]
        for r in history], [117]*4)
    story.append(Paragraph('Sources and limitations', styles['Heading2']))
    for url in dict.fromkeys([report['filing_url'], report['source'], extra['prior_filing_url']] + [r['filing_url'] for r in history if r.get('filing_url')]):
        story.append(p(url))
    story.append(p(f"ROIC assumed tax rate: {extra['assumed_tax_rate']:.1%}"))
    for text in report['limitations'] + extra['limitations']:
        story.append(p(text))
    story.append(p('Educational research only. No investment recommendations.'))
    def footer(canvas, doc):
        canvas.setFont('Helvetica', 8)
        canvas.drawRightString(540, 35, f'FinAgent Lab | {doc.page}')
    SimpleDocTemplate(buf, pagesize=letter, rightMargin=72,leftMargin=72,topMargin=55,bottomMargin=55).build(story,onFirstPage=footer,onLaterPages=footer)
    return buf.getvalue()
