import pandas as pd
excel_file_path = pd.ExcelFile('fixtures/data.xlsx')
sheet_names = excel_file_path.sheet_names
print(sheet_names)
for sheet in sheet_names:
    df = pd.read_excel(excel_file_path, sheet_name=sheet)
    print(f"Sheet: {sheet}")
    print(df.head())