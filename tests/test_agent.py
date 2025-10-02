
from agent.planner import extract_month_from_question, answer_question

def test_extract_month_june_2025():
    """Test extracting 'June 2025' format"""
    result = extract_month_from_question("What was revenue in June 2025?")
    assert result == "2025-06", f"Expected '2025-06' but got '{result}'"
    print("✓ Test passed: June 2025 extraction")

def test_extract_month_yyyy_mm():
    """Test extracting 'YYYY-MM' format"""
    result = extract_month_from_question("Show me 2025-07 revenue")
    assert result == "2025-07", f"Expected '2025-07' but got '{result}'"
    print("✓ Test passed: YYYY-MM extraction")

def test_answer_revenue_question():
    """Test answering a revenue question"""
    result = answer_question("What was revenue in June 2025?")
    assert "Revenue for 2025-06" in result, "Revenue answer not found"
    assert "$" in result, "No dollar amount in answer"
    print("✓ Test passed: Revenue question")

if __name__ == "__main__":
    print("Running tests...\n")
    test_extract_month_june_2025()
    test_extract_month_yyyy_mm()
    test_answer_revenue_question()
    print("\n✅ All tests passed!")