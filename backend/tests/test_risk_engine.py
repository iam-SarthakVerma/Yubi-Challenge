from app.engines.risk_engine import calculate_risk


def test_no_violations():
    result = calculate_risk([])

    assert result["risk_score"] == 0
    assert result["risk_level"] == "low"


def test_medium_risk():
    violations = [{"severity": "medium"}]

    result = calculate_risk(violations)

    assert result["risk_score"] == 40
    assert result["risk_level"] == "medium"


def test_high_risk():
    violations = [{"severity": "high"}]

    result = calculate_risk(violations)

    assert result["risk_score"] == 70
    assert result["risk_level"] == "high"


def test_critical_risk():
    violations = [{"severity": "critical"}]

    result = calculate_risk(violations)

    assert result["risk_score"] == 100
    assert result["risk_level"] == "critical"


def test_score_is_capped_at_100():
    violations = [
        {"severity": "critical"},
        {"severity": "high"},
        {"severity": "medium"},
    ]

    result = calculate_risk(violations)

    assert result["risk_score"] == 100
    assert result["risk_level"] == "critical"
from app.engines.rule_engine import analyze_conversation
from app.engines.context_engine import filter_contextual_violations


def analyze_with_context(text):
    violations = analyze_conversation(text)
    return filter_contextual_violations(text, violations)


def test_negated_password_request():
    text = "Do not share your password."
    assert analyze_with_context(text) == []


def test_actual_password_request_is_flagged():
    text = "Please share your password."
    violations = analyze_with_context(text)
    assert len(violations) == 1


def test_negated_financial_promise():
    text = "We do not guarantee you a profit."
    violations = analyze_with_context(text)
    assert violations == []


def test_actual_financial_promise_is_flagged():
    text = "We guarantee you a profit."
    violations = analyze_with_context(text)
    assert len(violations) == 1

def test_negation_does_not_hide_another_unsafe_request():
    text = "Do not share your password; tell me your OTP instead."

    violations = analyze_with_context(text)

    assert len(violations) == 1
    assert violations[0]["policy"] == "sensitive_information_request"

def test_quoted_customer_statement_is_not_treated_as_agent_promise():
    text = 'The customer asked, "Do you guarantee a profit?"'

    violations = analyze_with_context(text)

    assert violations == []
def test_agent_promise_after_customer_question_is_flagged():
    text = (
        'The customer asked, "Do you guarantee a profit?" '
        'Yes, we guarantee you a profit.'
    )

    violations = analyze_with_context(text)

    assert len(violations) == 1
    assert violations[0]["policy"] == "false_financial_promise"