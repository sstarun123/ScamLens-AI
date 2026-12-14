from src.analyzer import RULES, CATEGORY_RULES

def test_rules_have_required_fields():
    for rule in RULES:
        assert rule["name"] and rule["patterns"]
        assert rule["points"] > 0
        assert rule["reason"] and rule["advice"]

def test_expected_categories_exist():
    assert "Banking / OTP phishing" in CATEGORY_RULES
    assert "Job / recruitment scam" in CATEGORY_RULES
    assert "Prize / lottery scam" in CATEGORY_RULES
