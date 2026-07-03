from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

SUPPORTED_SAMPLING_RATES = {250, 500, 1000}


class ECGValidationRequest(BaseModel):
    lead_count: int
    sampling_rate_hz: int
    signal_samples: int
    model_confidence: float = Field(ge=0.0, le=1.0)


class ECGValidationResult(BaseModel):
    verdict: Literal["accept", "reject", "needs_human_review"]
    reason: str | None


def validate_ecg_request(payload: ECGValidationRequest) -> ECGValidationResult:
    if payload.lead_count != 12:
        return ECGValidationResult(verdict="reject", reason="lead_count_must_be_12")
    if payload.sampling_rate_hz not in SUPPORTED_SAMPLING_RATES:
        return ECGValidationResult(verdict="reject", reason="unsupported_sampling_rate_hz")
    if payload.signal_samples < payload.sampling_rate_hz * 5:
        return ECGValidationResult(verdict="reject", reason="signal_samples_too_short")
    if payload.model_confidence < 0.80:
        return ECGValidationResult(
            verdict="needs_human_review",
            reason="model_confidence_below_threshold",
        )
    return ECGValidationResult(verdict="accept", reason=None)
