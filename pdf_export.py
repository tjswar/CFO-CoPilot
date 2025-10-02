from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from io import BytesIO
import pandas as pd

def create_pdf_report(month):
    """Generate a PDF report with key financial metrics"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title = Paragraph(f"<b>CFO Financial Report - {month}</b>", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Load data
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    budget = pd.read_excel('fixtures/data.xlsx', sheet_name='budget')
    cash_sheet = pd.read_excel('fixtures/data.xlsx', sheet_name='cash')
    
    month_data = actuals[actuals['month'] == month]
    budget_month_data = budget[budget['month'] == month]
    
    # 1. Revenue vs Budget Section
    story.append(Paragraph("<b>1. Revenue vs Budget</b>", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    
    actual_revenue = month_data[month_data['account_category'] == 'Revenue']['amount'].sum()
    budget_revenue = budget_month_data[budget_month_data['account_category'] == 'Revenue']['amount'].sum()
    variance = actual_revenue - budget_revenue
    variance_pct = (variance / budget_revenue * 100) if budget_revenue != 0 else 0.0
    
    revenue_data = [
        ['Metric', 'Amount'],
        ['Actual Revenue', f'${actual_revenue:,.0f}'],
        ['Budget Revenue', f'${budget_revenue:,.0f}'],
        ['Variance', f'${variance:,.0f}'],
        ['Variance %', f'{variance_pct:.1f}%']
    ]
    
    revenue_table = Table(revenue_data, colWidths=[3*inch, 2*inch])
    revenue_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(revenue_table)
    story.append(Spacer(1, 0.3*inch))
    
    # 2. Opex Breakdown Section
    story.append(Paragraph("<b>2. Operating Expenses Breakdown</b>", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    
    opex_data = month_data[month_data['account_category'].str.startswith('Opex:')]
    total_opex = opex_data['amount'].sum()
    
    opex_breakdown = opex_data.groupby('account_category')['amount'].sum().reset_index()
    opex_breakdown = opex_breakdown.sort_values(by='amount', ascending=False)
    opex_breakdown['pct'] = (opex_breakdown['amount'] / total_opex) * 100
    
    opex_table_data = [['Category', 'Amount', 'Percentage']]
    for _, row in opex_breakdown.iterrows():
        opex_table_data.append([
            row['account_category'],
            f"${row['amount']:,.0f}",
            f"{row['pct']:.1f}%"
        ])
    opex_table_data.append(['Total Opex', f'${total_opex:,.0f}', '100%'])
    
    opex_table = Table(opex_table_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
    opex_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -2), colors.beige),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(opex_table)
    story.append(Spacer(1, 0.3*inch))
    
    # 3. Cash Position Section
    story.append(Paragraph("<b>3. Cash Position</b>", styles['Heading2']))
    story.append(Spacer(1, 0.1*inch))
    
    current_cash_row = cash_sheet[cash_sheet['month'] == month]
    if not current_cash_row.empty:
        current_cash = current_cash_row['cash_usd'].values[0]
        
        # Calculate burn rate
        month_dt = pd.to_datetime(month)
        last_3_months = [
            (month_dt - pd.DateOffset(months=2)).strftime('%Y-%m'),
            (month_dt - pd.DateOffset(months=1)).strftime('%Y-%m'),
            month
        ]
        
        burns = []
        for m in last_3_months:
            m_data = actuals[actuals['month'] == m]
            revenue = m_data[m_data['account_category'] == 'Revenue']['amount'].sum()
            cogs = m_data[m_data['account_category'] == 'COGS']['amount'].sum()
            opex = m_data[m_data['account_category'].str.startswith('Opex:')]['amount'].sum()
            net_income = revenue - cogs - opex
            burn = -net_income
            burns.append(burn)
        
        avg_burn = sum(burns) / len(burns)
        
        if avg_burn > 0:
            runway_months = current_cash / avg_burn
            cash_data = [
                ['Metric', 'Value'],
                ['Current Cash', f'${current_cash:,.0f}'],
                ['Avg Monthly Burn', f'${avg_burn:,.0f}'],
                ['Cash Runway', f'{runway_months:.1f} months']
            ]
        else:
            cash_data = [
                ['Metric', 'Value'],
                ['Current Cash', f'${current_cash:,.0f}'],
                ['Status', 'Profitable (no burn)']
            ]
        
        cash_table = Table(cash_data, colWidths=[3*inch, 2*inch])
        cash_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(cash_table)
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    return buffer