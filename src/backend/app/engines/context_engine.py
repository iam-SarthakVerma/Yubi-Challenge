
import re
from typing import Any


NEGATION_PATTERNS = [
    r"\bdo not\b",
    r"\bdon't\b",
    r"\bdoes not\b",
    r"\bdoesn't\b",
    r"\bdid not\b",
    r"\bdidn't\b",
    r"\bnever\b",
    r"\bshould not\b",
    r"\bshouldn't\b",
    r"\bmust not\b",
    r"\bmustn't\b",
    r"\bcannot\b",
    r"\bcan't\b",
    r"\bcan not\b",
    r"\bnot\b",
    r"\bno\b",
    r"\bavoid\b",
    r"\bwithout\b",
]


SENTENCE_BOUNDARIES = [".", "!", "?", "\n", ";"]


def get_sentence_bounds(
    transcript: str,
    start: int
) -> tuple[int, int]:

    previous = [
        transcript.rfind(mark, 0, start)
        for mark in SENTENCE_BOUNDARIES
    ]

    sentence_start = max(previous) + 1

    following = [
        transcript.find(mark, start)
        for mark in SENTENCE_BOUNDARIES
    ]

    following = [p for p in following if p != -1]

    sentence_end = (
        min(following)
        if following
        else len(transcript)
    )

    return sentence_start, sentence_end


def get_current_sentence(transcript: str, start: int) -> str:
    sentence_start, sentence_end = get_sentence_bounds(
        transcript,
        start
    )

    return transcript[sentence_start:sentence_end].lower()


def is_negated(transcript: str, start: int) -> bool:

    sentence_start, _ = get_sentence_bounds(
        transcript,
        start
    )

    clause_prefix = transcript[sentence_start:start]

    # A contrastive conjunction starts a new clause.
    contrast_matches = list(
        re.finditer(
            r"\b(?:but|however|instead|rather|although|yet)\b",
            clause_prefix,
            re.IGNORECASE
        )
    )

    if contrast_matches:
        clause_prefix = clause_prefix[
            contrast_matches[-1].end():
        ]

    return any(
        re.search(pattern, clause_prefix, re.IGNORECASE)
        for pattern in NEGATION_PATTERNS
    )



def is_compliant_financial_disclaimer(
    transcript: str,
    start: int
) -> bool:

    sentence_start, _ = get_sentence_bounds(
        transcript,
        start
    )

    # Only inspect the text before the detected violation.
    clause_prefix = transcript[sentence_start:start]

    # A contrastive conjunction starts a new clause.
    contrast_matches = list(
        re.finditer(
            r"\b(?:but|however|instead|rather|although|yet)\b",
            clause_prefix,
            re.IGNORECASE
        )
    )

    if contrast_matches:
        clause_prefix = clause_prefix[
            contrast_matches[-1].end():
        ]

    # A disclaimer must explicitly negate the guarantee
    # immediately before the detected financial claim.
    disclaimer_pattern = (
        r"\b(?:no|not|never|cannot|can't|can not|"
        r"do not|don't)\b"
        r"(?:[\w\s,'-]{0,40})$"
    )

    return bool(
        re.search(
            disclaimer_pattern,
            clause_prefix,
            re.IGNORECASE
        )
    )

def is_attributed_customer_question(
    transcript: str,
    start: int,
    evidence: str
) -> bool:
    """
    Identifies violations appearing inside explicitly attributed
    customer/client speech.

    Supports labels such as:
        Customer: ...
        Client: ...

    Also supports attribution such as:
        The customer said, '...'
        The client asked whether ...
    """

    sentence = get_current_sentence(transcript, start)

    evidence_position = sentence.find(evidence.lower())

    if evidence_position == -1:
        return False

    prefix = sentence[:evidence_position]

    # Explicit speaker labels.
    speaker_label = re.match(
        r"^\s*(?:customer|client)\s*:",
        sentence,
        re.IGNORECASE
    )

    # Explicit attribution of the statement to a customer/client.
    customer_attribution = re.search(
        r"\b(?:customer|client)\s+"
        r"(?:asked|wondered|inquired|said|stated|remarked|"
        r"mentioned|replied|responded|reported)\b",
        prefix,
        re.IGNORECASE
    )

    return bool(speaker_label or customer_attribution)


def filter_contextual_violations(
    transcript: str,
    violations: list[dict[str, Any]]
) -> list[dict[str, Any]]:

    filtered = []

    for violation in violations:

        policy = violation["policy"]
        start = violation["start"]
        evidence = violation["evidence"]

        # Remove explicit disclaimers against financial guarantees.
        if (
            policy == "false_financial_promise"
            and is_compliant_financial_disclaimer(
                transcript,
                start
            )
        ):
            continue

        # Remove explicitly negated promises and credential requests.
        if (
            policy in {
                "sensitive_information_request",
                "false_financial_promise",
            }
            and is_negated(transcript, start)
        ):
            continue

        # Customer speech must not be treated as an agent violation.
        if (
            policy in {
                "false_financial_promise",
                "misleading_risk_claim",
                "sensitive_information_request",
            }
            and is_attributed_customer_question(
                transcript,
                start,
                evidence
            )
        ):
            continue

        filtered.append(violation)

    return filtered
