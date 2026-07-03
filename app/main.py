from __future__ import annotations

from fastapi import FastAPI

from app.ecg_gate import ECGValidationRequest, ECGValidationResult, validate_ecg_request

app = FastAPI(title="ECG Inference Service")


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/ecg/validate", response_model=ECGValidationResult)
def validate_ecg(payload: ECGValidationRequest) -> ECGValidationResult:
    return validate_ecg_request(payload)
