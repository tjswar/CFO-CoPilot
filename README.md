# CFO Copilot

An AI-powered financial assistant that enables CFOs to ask natural language questions about company financials and receive instant answers with detailed breakdowns.

## Overview

This project was built as part of an FP&A coding assignment to demonstrate how AI agents can simplify financial analysis. The system reads financial data from Excel files and answers questions about revenue, profitability, expenses, and cash position.

## Features

### Financial Metrics
- **Revenue vs Budget Analysis** - Compare actual revenue against budgeted amounts with variance calculations in dollars and percentages
- **Gross Margin Calculation** - Calculate and display gross margin percentage: (Revenue - COGS) / Revenue × 100
- **Operating Expense Breakdown** - Break down Opex by category (Marketing, Sales, R&D, G&A) with percentages
- **EBITDA Calculation** - Calculate earnings: Revenue - COGS - Opex
- **Cash Runway Analysis** - Determine months of runway remaining based on average burn rate over last 3 months

### Natural Language Processing
- Understands questions in multiple formats: "June 2025" or "2025-06"
- Pattern-based query parsing using regex
- Routes questions to appropriate analysis functions

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Excel file with financial data (4 sheets: actuals, budget, cash, fx)

## Installation

1. Clone or download the project
2. Create and activate virtual environment (recommended): `python -m venv venv` then `source venv/bin/activate` (Mac/Linux) or `venv\Scripts\activate` (Windows)
3. Install dependencies: `pip install -r requirements.txt`
4. Add your `data.xlsx` file to the `fixtures/` folder

## Usage

Run the Web Application: `streamlit run app.py` (opens at http://localhost:8501)
Run Tests: `python tests/test_agent.py`

## Example Questions

- "What was revenue in June 2025?"
- "What was June 2025 revenue vs budget?"
- "What's the gross margin for June 2025?"
- "Show me EBITDA for 2025-06"
- "Break down Opex for June 2025"
- "What's the cash runway for June 2025?"

## Project Structure

cfo-copilot/
├── app.py                      # Streamlit web interface
├── agent/
│   ├── __init__.py            # Package initialization
│   └── planner.py             # Query parsing and financial analysis
├── fixtures/
│   └── data.xlsx              # Financial data
├── tests/
│   └── test_agent.py          # Unit tests
├── requirements.txt            # Python dependencies
└── README.md                  # This file

## Data Format

Your data.xlsx file must contain 4 sheets:
- actuals: month, entity, account_category, amount, currency
- budget: same structure as actuals
- cash: month, entity, cash_usd
- fx: month, currency, rate_to_usd

## How It Works

1. Query Parsing: User enters a natural language question
2. Date Extraction: Agent extracts the month using regex patterns
3. Intent Detection: Keywords determine which analysis function to call
4. Data Loading: Excel sheets are loaded using pandas
5. Calculation: Financial metrics are calculated
6. Response: Formatted answer is returned and displayed

## Technologies Used

- Streamlit (1.29.0) - Web application framework
- Pandas (2.1.4) - Data manipulation and analysis
- openpyxl (3.1.2) - Excel file reading

## Design Decisions

Why Pattern Matching Instead of LLM?
- Speed: Instant responses with no API latency
- Reliability: Predictable parsing behavior
- Cost: No API costs
- Simplicity: Appropriate for limited scope

## Limitations

- Only handles predefined question patterns
- Requires specific month format
- Single currency focus (USD)
- No authentication or multi-user support

## Future Enhancements

- LLM integration for better natural language understanding
- Multi-currency support with FX conversion
- Data visualization with interactive charts
- Export reports to PDF/Excel
- Date ranges and quarters support

## Troubleshooting

Module Not Found Error: Ensure you're in cfo-copilot directory, verify agent/__init__.py exists, check virtual environment is activated
Data Loading Issues: Verify data.xlsx is in fixtures/ folder with all 4 required sheets
Streamlit Won't Start: Run `pip install --upgrade streamlit`

## Development Time

Built in approximately 2-3 hours as an FP&A coding assignment demonstration.