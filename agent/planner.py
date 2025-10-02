import pandas as pd
import re
import plotly.graph_objects as go
import plotly.express as px

def extract_month_from_question(question):
    month_map = {
        'january': '01', 'february': '02', 'march': '03',
        'april': '04', 'may': '05', 'june': '06',
        'july': '07', 'august': '08', 'september': '09',
        'october': '10', 'november': '11', 'december': '12'
    }
    
    question_lower = question.lower()
    
    pattern1 = r'(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{4})'
    match1 = re.search(pattern1, question_lower)
    if match1:
        month_name = match1.group(1)
        year = match1.group(2)
        month_num = month_map[month_name]
        return f"{year}-{month_num}"
    
    pattern2 = r'(\d{4})-(\d{2})'
    match2 = re.search(pattern2, question)
    if match2:
        return match2.group(0)
    
    return None

def get_revenue_for_month(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    revenue_data = month_data[month_data['account_category'] == 'Revenue']
    total_revenue = revenue_data['amount'].sum()
    return total_revenue

def get_revenue_vs_budget(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    revenue_data = month_data[month_data['account_category'] == 'Revenue']
    actual_revenue = revenue_data['amount'].sum()
   
    budget = pd.read_excel('fixtures/data.xlsx', sheet_name='budget')
    budget_month_data = budget[budget['month'] == month]
    budget_revenue_data = budget_month_data[budget_month_data['account_category'] == 'Revenue']
    budget_revenue = budget_revenue_data['amount'].sum()
   
    variance = actual_revenue - budget_revenue
    variance_pct = (variance / budget_revenue * 100) if budget_revenue != 0 else 0.0
    
    # Create chart
    fig = go.Figure(data=[
        go.Bar(name='Actual', x=['Revenue'], y=[actual_revenue]),
        go.Bar(name='Budget', x=['Revenue'], y=[budget_revenue])
    ])
    fig.update_layout(title=f'Revenue vs Budget - {month}', barmode='group')
    
    text = f"""Revenue vs Budget for {month}:
    Actual: ${actual_revenue:,.0f}
    Budget: ${budget_revenue:,.0f}
    Variance: ${variance:,.0f} ({variance_pct:.1f}%)"""
    
    return {"text": text, "chart": fig}
    
def get_gross_margin(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    
    revenue_data = month_data[month_data['account_category'] == 'Revenue']
    total_revenue = revenue_data['amount'].sum()
    
    cogs_data = month_data[month_data['account_category'] == 'COGS']
    total_cogs = cogs_data['amount'].sum()
    
    gross_margin = total_revenue - total_cogs
    if total_revenue == 0:
        gross_margin_pct = 0.0
    else:
        gross_margin_pct = (gross_margin / total_revenue) * 100
    
    return f"""Gross Margin for {month}:
    Total Revenue: ${total_revenue:,.0f}
    Total COGS: ${total_cogs:,.0f}
    Gross Margin: ${gross_margin:,.0f} ({gross_margin_pct:.1f}%)"""

def get_opex_breakdown(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    
    opex_data = month_data[month_data['account_category'].str.startswith('Opex:')]
    opex_summary = opex_data.groupby('account_category')['amount'].sum().reset_index()
    total_opex = opex_summary['amount'].sum()
    opex_summary = opex_summary.sort_values(by='amount', ascending=False)
    breakdown_lines = [f"    {row['account_category']}: ${row['amount']:,.0f}" for _, row in opex_summary.iterrows()]
    breakdown_text = "\n".join(breakdown_lines) if breakdown_lines else "    No Opex data available."
    return f"""Opex Breakdown for {month} (Total Opex: ${total_opex:,.0f}):
{breakdown_text}"""

def get_ebitda(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    
    
    revenue = month_data[month_data['account_category'] == 'Revenue']['amount'].sum()
    cogs = month_data[month_data['account_category'] == 'COGS']['amount'].sum()
    opex = month_data[month_data['account_category'].str.startswith('Opex:')]['amount'].sum()
   
    ebitda = revenue - cogs - opex
    return f"""EBITDA for {month}:
    Revenue: ${revenue:,.0f}
    COGS: ${cogs:,.0f}
    Opex: ${opex:,.0f}
    EBITDA: ${ebitda:,.0f}"""


def get_cash_runway(month):
    
    cash_sheet = pd.read_excel('fixtures/data.xlsx', sheet_name='cash')
    current_cash_row = cash_sheet[cash_sheet['month'] == month]
    if current_cash_row.empty:
        return "No cash data available for this month."
    current_cash = current_cash_row['cash_usd'].values[0]
    
    
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    
    
    month_dt = pd.to_datetime(month)
    last_3_months = [
        (month_dt - pd.DateOffset(months=2)).strftime('%Y-%m'),
        (month_dt - pd.DateOffset(months=1)).strftime('%Y-%m'),
        month
    ]
    
    
    burns = []
    for m in last_3_months:
        month_data = actuals[actuals['month'] == m]
        revenue = month_data[month_data['account_category'] == 'Revenue']['amount'].sum()
        cogs = month_data[month_data['account_category'] == 'COGS']['amount'].sum()
        opex = month_data[month_data['account_category'].str.startswith('Opex:')]['amount'].sum()
        net_income = revenue - cogs - opex  
        burn = -net_income  
        burns.append(burn)
    
    
    avg_burn = sum(burns) / len(burns)
    
    if avg_burn <= 0:
        return f"Company is profitable (no burn). Current Cash: ${current_cash:,.0f}"
    
    
    runway_months = current_cash / avg_burn
    
    return f"""Cash Runway for {month}:
Current Cash: ${current_cash:,.0f}
Average Monthly Burn (last 3 months): ${avg_burn:,.0f}
Cash Runway: {runway_months:.1f} months"""


def get_revenue_vs_budget_with_chart(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    revenue_data = month_data[month_data['account_category'] == 'Revenue']
    actual_revenue = revenue_data['amount'].sum()
   
    budget = pd.read_excel('fixtures/data.xlsx', sheet_name='budget')
    budget_month_data = budget[budget['month'] == month]
    budget_revenue_data = budget_month_data[budget_month_data['account_category'] == 'Revenue']
    budget_revenue = budget_revenue_data['amount'].sum()
   
    variance = actual_revenue - budget_revenue
    variance_pct = (variance / budget_revenue * 100) if budget_revenue != 0 else 0.0
    
    # Create chart
    fig = go.Figure(data=[
        go.Bar(name='Actual', x=['Revenue'], y=[actual_revenue], marker_color='#2E86AB'),
        go.Bar(name='Budget', x=['Revenue'], y=[budget_revenue], marker_color='#A23B72')
    ])
    fig.update_layout(
        title=f'Revenue vs Budget - {month}',
        barmode='group',
        yaxis_title='Amount ($)',
        height=400
    )
    
    text = f"""Revenue vs Budget for {month}:
    Actual: ${actual_revenue:,.0f}
    Budget: ${budget_revenue:,.0f}
    Variance: ${variance:,.0f} ({variance_pct:.1f}%)"""
    
    return {"text": text, "chart": fig}

def get_gross_margin_with_chart(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    
    revenue_data = month_data[month_data['account_category'] == 'Revenue']
    total_revenue = revenue_data['amount'].sum()
   
    cogs_data = month_data[month_data['account_category'] == 'COGS']
    total_cogs = cogs_data['amount'].sum()
   
    gross_margin = total_revenue - total_cogs
    gross_margin_pct = (gross_margin / total_revenue * 100) if total_revenue != 0 else 0.0
    
    # Create chart
    fig = go.Figure(data=[
        go.Bar(name='Revenue', x=[''], y=[total_revenue], marker_color='#06A77D'),
        go.Bar(name='COGS', x=[''], y=[total_cogs], marker_color='#D4636D'),
        go.Bar(name='Gross Profit', x=[''], y=[gross_margin], marker_color='#F18F01')
    ])
    fig.update_layout(
        title=f'Gross Margin Breakdown - {month}',
        yaxis_title='Amount ($)',
        height=400
    )
    
    text = f"""Gross Margin for {month}:
    Total Revenue: ${total_revenue:,.0f}
    Total COGS: ${total_cogs:,.0f}
    Gross Margin: ${gross_margin:,.0f} ({gross_margin_pct:.1f}%)"""
    
    return {"text": text, "chart": fig}

def get_opex_breakdown_with_chart(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    
    opex_data = month_data[month_data['account_category'].str.startswith('Opex:')]
    total_opex = opex_data['amount'].sum()
    
    if total_opex == 0:
        return f"No Opex data available for {month}."
    
    breakdown = opex_data.groupby('account_category')['amount'].sum().reset_index()
    breakdown = breakdown.sort_values(by='amount', ascending=False)
    breakdown['pct'] = (breakdown['amount'] / total_opex) * 100
    
    # Create pie chart
    fig = px.pie(
        breakdown,
        values='amount',
        names='account_category',
        title=f'Operating Expenses Breakdown - {month}',
        hole=0.3
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    
    breakdown_lines = [f"  - {row['account_category']}: ${row['amount']:,.0f} ({row['pct']:.1f}%)" for _, row in breakdown.iterrows()]
    breakdown_str = "\n".join(breakdown_lines)
    
    text = f"""Opex Breakdown for {month} (Total: ${total_opex:,.0f}):
{breakdown_str}"""
    
    return {"text": text, "chart": fig}

def get_cash_runway_with_chart(month):
    cash_sheet = pd.read_excel('fixtures/data.xlsx', sheet_name='cash')
    
    # Get cash trend data
    cash_trend = cash_sheet.sort_values('month')
    
    current_cash_row = cash_sheet[cash_sheet['month'] == month]
    if current_cash_row.empty:
        return "No cash data available for this month."
    current_cash = current_cash_row['cash_usd'].values[0]
    
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    
    month_dt = pd.to_datetime(month)
    last_3_months = [
        (month_dt - pd.DateOffset(months=2)).strftime('%Y-%m'),
        (month_dt - pd.DateOffset(months=1)).strftime('%Y-%m'),
        month
    ]
    
    burns = []
    for m in last_3_months:
        month_data = actuals[actuals['month'] == m]
        revenue = month_data[month_data['account_category'] == 'Revenue']['amount'].sum()
        cogs = month_data[month_data['account_category'] == 'COGS']['amount'].sum()
        opex = month_data[month_data['account_category'].str.startswith('Opex:')]['amount'].sum()
        net_income = revenue - cogs - opex
        burn = -net_income
        burns.append(burn)
    
    avg_burn = sum(burns) / len(burns)
    
    # Create cash trend chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=cash_trend['month'],
        y=cash_trend['cash_usd'],
        mode='lines+markers',
        name='Cash Balance',
        line=dict(color='#06A77D', width=3),
        marker=dict(size=8)
    ))
    fig.update_layout(
        title=f'Cash Position Over Time',
        xaxis_title='Month',
        yaxis_title='Cash (USD)',
        height=400
    )
    
    if avg_burn <= 0:
        text = f"Company is profitable (no burn). Current Cash: ${current_cash:,.0f}"
    else:
        runway_months = current_cash / avg_burn
        text = f"""Cash Runway for {month}:
Current Cash: ${current_cash:,.0f}
Average Monthly Burn (last 3 months): ${avg_burn:,.0f}
Cash Runway: {runway_months:.1f} months"""
    
    return {"text": text, "chart": fig}

def answer_question(question):
    month = extract_month_from_question(question)
    
    if not month:
        return "Sorry, I couldn't understand the month you're asking about."
    
    question_lower = question.lower()
    
    if 'budget' in question_lower or 'vs budget' in question_lower:
        return get_revenue_vs_budget_with_chart(month)
    elif 'gross margin' in question_lower or 'margin' in question_lower:
        return get_gross_margin_with_chart(month)
    elif 'opex' in question_lower or 'operating expense' in question_lower:
        return get_opex_breakdown_with_chart(month)
    elif 'ebitda' in question_lower:
        return get_ebitda(month)
    elif 'cash runway' in question_lower or 'runway' in question_lower:
        return get_cash_runway_with_chart(month)
    elif 'revenue' in question_lower:
        revenue = get_revenue_for_month(month)
        return f"Revenue for {month}: ${revenue:,.0f}"
    else:
        return "I can answer questions about: revenue, budget, gross margin, opex, EBITDA, and cash runway."