from typing import Any

SEVERITY_SCORES = {
    "critical": 100,
    "high": 70,
    "medium": 40,
    "low": 15,
}


def calculate_risk(violations: list[dict[str, Any]]) -> dict[str, Any]:
    if not violations:
        return {
            "risk_score": 0,
            "risk_level": "low",
        }

    total_score = sum(
        SEVERITY_SCORES.get(
            violation["severity"].lower(), 0
        )
        for violation in violations
    )

    risk_score = min(total_score, 100)

    if risk_score >= 80:
        risk_level = "critical"
    elif risk_score >= 50:
        risk_level = "high"
    elif risk_score >= 20:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
    }
