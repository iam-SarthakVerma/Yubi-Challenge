from pydantic import BaseModel, Field, field_validator, model_validator


class TranscriptSegment(BaseModel):
    speaker: str
    text: str = Field(min_length=1, max_length=10000)

    @field_validator("speaker", "text")
    @classmethod
    def validate_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field cannot be empty or whitespace")
        return value

    @field_validator("speaker")
    @classmethod
    def validate_speaker(cls, value: str) -> str:
        normalized = value.strip().lower()

        if normalized not in {"agent", "customer"}:
            raise ValueError("Speaker must be agent or customer")

        return normalized


class ConversationRequest(BaseModel):
    call_id: str = Field(min_length=1, max_length=100)
    transcript: str | None = Field(default=None, max_length=50000)
    segments: list[TranscriptSegment] | None = None

    @field_validator("call_id")
    @classmethod
    def validate_call_id(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Call ID cannot be empty")
        return value

    @field_validator("transcript")
    @classmethod
    def validate_transcript(cls, value):
        if value is not None and not value.strip():
            raise ValueError("Transcript cannot be empty or whitespace")
        return value

    @model_validator(mode="after")
    def validate_input(self):
        if (self.transcript is None) == (self.segments is None):
            raise ValueError(
                "Provide exactly one of transcript or segments"
            )

        if self.segments is not None and not self.segments:
            raise ValueError("Segments cannot be empty")

        return self
