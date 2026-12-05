
from typing import Any


VALID_SPEAKERS = {"agent", "customer"}


def validate_speakers(
    segments: list[dict[str, Any]]
) -> list[dict[str, Any]]:

    validated = []

    for segment in segments:
        speaker = segment["speaker"].strip().lower()

        if speaker not in VALID_SPEAKERS:
            raise ValueError(
                f"Unsupported speaker: {speaker}"
            )

        validated.append({
            "speaker": speaker,
            "text": segment["text"],
        })

    return validated


def get_agent_transcript(
    segments: list[dict[str, Any]]
) -> str:

    validated = validate_speakers(segments)

    return " ".join(
        segment["text"]
        for segment in validated
        if segment["speaker"] == "agent"
    )
