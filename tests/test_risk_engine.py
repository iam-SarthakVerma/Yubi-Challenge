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


def test_risk_score_always_stays_within_valid_range():
    violations = [
        {"severity": "critical"},
        {"severity": "high"},
        {"severity": "medium"},
    ]

    result = calculate_risk(violations)

    assert 0 <= result["risk_score"] <= 100


def test_risk_score_is_deterministic():
    violations = [
        {"severity": "high"},
        {"severity": "medium"},
    ]

    first_result = calculate_risk(violations)
    second_result = calculate_risk(violations)

    assert first_result == second_result


def test_multiple_independent_violations_accumulate():
    violations = [
        {"severity": "medium"},
        {"severity": "high"},
    ]

    result = calculate_risk(violations)

    assert result["risk_score"] == 100
    assert result["risk_level"] == "critical"


def test_low_severity_violation():
    violations = [{"severity": "low"}]

    result = calculate_risk(violations)

    assert result["risk_score"] == 15
    assert result["risk_level"] == "low"


def test_unknown_severity_does_not_increase_score():
    violations = [{"severity": "unknown"}]

    result = calculate_risk(violations)

    assert result["risk_score"] == 0
    assert result["risk_level"] == "low"


def test_rule_engine_is_deterministic():
    from app.engines.rule_engine import analyze_conversation

    transcript = (
        "Our investment guarantees you a profit. "
        "Please share your password."
    )

    first = analyze_conversation(transcript)
    second = analyze_conversation(transcript)

    assert first == second


def test_rule_engine_handles_different_financial_wording():
    from app.engines.rule_engine import analyze_conversation

    transcript = "We guarantee returns."

    violations = analyze_with_context(transcript)

    assert any(
        v["policy"] == "false_financial_promise"
        for v in violations
    )


def test_rule_engine_preserves_evidence_offsets():
    from app.engines.rule_engine import analyze_conversation

    transcript = (
        "Hello. Our investment guarantees you a profit. Thank you."
    )

    violations = analyze_conversation(transcript)

    assert violations

    for violation in violations:
        assert transcript[violation["start"]:violation["end"]] == (
            violation["evidence"]
        )


def test_rule_engine_does_not_duplicate_identical_matches():
    from app.engines.rule_engine import analyze_conversation

    transcript = "We guarantee you a profit."

    violations = analyze_conversation(transcript)

    matches = [
        v for v in violations
        if v["policy"] == "false_financial_promise"
    ]

    assert len(matches) == 1
