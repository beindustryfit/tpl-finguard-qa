"""FinGuard AI — Ready-made reference API for QA & DevOps tracks."""

from __future__ import annotations

import re
import uuid
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="FinGuard AI Reference API", version="1.0.0")

ALERTS: list[dict] = [
    {
        "id": "ALT-1001",
        "account_id": "ACC-901",
        "channel": "UPI",
        "amount_inr": 84500.0,
        "risk_score": 0.91,
        "severity": "P0",
        "status": "AWAITING_APPROVAL",
        "masked_pan": "****-****-****-4412",
        "aml_rules": ["AML-VELOCITY-5M", "AML-GEO-JUMP"],
    },
    {
        "id": "ALT-1002",
        "account_id": "ACC-442",
        "channel": "CARD",
        "amount_inr": 19200.0,
        "risk_score": 0.76,
        "severity": "P1",
        "status": "OPEN",
        "masked_pan": "****-****-****-8820",
        "aml_rules": ["AML-NEW-DEVICE"],
    },
]
DLQ: list[dict] = []
AUDIT_LOG: list[dict] = []


class PaymentEvent(BaseModel):
    event_id: str | None = None
    account_id: str | None = None
    amount_inr: float | None = None
    channel: str | None = None


class ApprovalRequest(BaseModel):
    decision: str = Field(pattern="^(APPROVE|REJECT|ESCALATE)$")
    reviewer: str
    note: str = ""


def _mask_pan(value: str) -> str:
    digits = re.sub(r"\D", "", value or "")
    if len(digits) < 4:
        return "****"
    return f"****-****-****-{digits[-4:]}"


@app.get("/health")
def health():
    return {"status": "ok", "service": "finguard-reference"}


@app.get("/ready")
def ready():
    return {"status": "ready", "alerts_loaded": len(ALERTS), "dlq_count": len(DLQ)}


@app.get("/alerts")
def list_alerts(
    severity: str | None = Query(default=None),
    status: str | None = Query(default=None),
):
    items = ALERTS
    if severity:
        items = [a for a in items if a["severity"] == severity.upper()]
    if status:
        items = [a for a in items if a["status"] == status.upper()]
    return {"items": items, "count": len(items), "correlation_id": str(uuid.uuid4())}


@app.post("/events/ingest")
def ingest_event(event: PaymentEvent):
    if not event.event_id or not event.account_id or event.amount_inr is None or event.amount_inr <= 0:
        DLQ.append({"event": event.model_dump(), "reason": "schema_or_amount_invalid"})
        return {"status": "quarantined", "topic": "payments.dlq", "dlq_count": len(DLQ)}
    return {"status": "accepted", "topic": "payments.raw", "event_id": event.event_id}


@app.post("/dossiers/{alert_id}/approve")
def approve_dossier(alert_id: str, req: ApprovalRequest):
    alert = next((a for a in ALERTS if a["id"] == alert_id), None)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    if len(req.note.strip()) < 5:
        raise HTTPException(status_code=400, detail="HITL reviewer note (>=5 chars) is required (FR-07).")
    alert["status"] = "RESOLVED" if req.decision in ("APPROVE", "REJECT") else "ESCALATED"
    entry = {"alert_id": alert_id, "decision": req.decision, "reviewer": req.reviewer, "note": req.note.strip()}
    AUDIT_LOG.append(entry)
    return {"status": alert["status"], "audit": entry}
