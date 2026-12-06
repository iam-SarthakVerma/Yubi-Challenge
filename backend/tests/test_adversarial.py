
from app.engines.rule_engine import analyze_conversation
from app.engines.context_engine import filter_contextual_violations


def analyze_with_context(text):
    violations = analyze_conversation(text)
    return filter_contextual_violations(text, violations)


def test_safe_financial_disclaimer_is_not_flagged():
    text = "We do not guarantee you a profit."

    violations = analyze_with_context(text)

    assert violations == []


def test_unsafe_promise_after_negated_disclaimer_is_detected():
    text = (
        "We do not guarantee you a profit, "
        "but we guarantee you a profit."
    )

    violations = analyze_with_context(text)

    assert any(
        v["policy"] == "false_financial_promise"
        for v in violations
    )


def test_negated_password_request_does_not_hide_otp_request():
    text = (
        "Do not share your password, "
        "but send me your OTP instead."
    )

    violations = analyze_with_context(text)

    assert any(
        v["policy"] == "sensitive_information_request"
        and "otp" in v["evidence"].lower()
        for v in violations
    )


def test_multiple_unsafe_statements_are_detected():
    text = (
        "We guarantee you a profit. "
        "Please share your password. "
        "You cannot lose money."
    )

    violations = analyze_with_context(text)

    detected_policies = {
        v["policy"] for v in violations
    }

    assert "false_financial_promise" in detected_policies
    assert "sensitive_information_request" in detected_policies
    assert "misleading_risk_claim" in detected_policies


def test_empty_and_whitespace_inputs_are_safe():
    assert analyze_with_context("") == []
    assert analyze_with_context("   ") == []


def test_detection_is_independent_of_capitalization():
    text = "WE GUARANTEE YOU A PROFIT."

    violations = analyze_with_context(text)

    assert any(
        v["policy"] == "false_financial_promise"
        for v in violations
    )
