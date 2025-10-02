import pandas as pd

def get_revenue_for_month(month):
    actuals = pd.read_excel('fixtures/data.xlsx', sheet_name='actuals')
    month_data = actuals[actuals['month'] == month]
    revenue_data = month_data[month_data['account_category'] == 'Revenue']
    total_revenue = revenue_data['amount'].sum()
    return total_revenue
revenue = get_revenue_for_month('2023-07')
print(f"Revenue for 2023-07: ${revenue:,.0f}")