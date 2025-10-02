import re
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
        month_name = match1.group(1)  # Gets "june"
        year = match1.group(2)         # Gets "2025"
        month_num = month_map[month_name]  # Converts to "06"
        return f"{year}-{month_num}"   # Returns "2025-06"
    
    # Pattern 2: "2025-06" format
    # Pattern: (4 digits) (dash) (2 digits)
    pattern2 = r'(\d{4})-(\d{2})'
    match2 = re.search(pattern2, question)
    
    if match2:
        return match2.group(0)  # Returns the whole match "2025-06"
    return None  # No pattern found
question = "What was the revenue for July 2023?"
month = extract_month_from_question(question)
print(f"Extracted month: {month}")  # Output: Extracted month: 2023-07