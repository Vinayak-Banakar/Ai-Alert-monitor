import logging
import os
import time
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

from app.ai_summarizer import summarize_alerts

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("ai-alert-monitor.app")

app = FastAPI(
    title="AI Alert & Deployment Monitor",
    version="1.0.0",
    description="Receives Prometheus Alertmanager webhooks and generates SRE root-cause summaries.",
)

# Prometheus Metrics
HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests processed",
    ["method", "endpoint", "status_code"],
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)
ALERTS_RECEIVED_TOTAL = Counter(
    "alerts_received_total",
    "Total alerts received from Alertmanager",
    ["alertname", "status"],
)
AI_SUMMARIES_TOTAL = Counter(
    "ai_summaries_generated_total",
    "Total AI alert summaries generated",
    ["mode"],
)


class AlertItem(BaseModel):
    status: str = "firing"
    labels: Dict[str, Any] = Field(default_factory=dict)
    annotations: Dict[str, Any] = Field(default_factory=dict)
    startsAt: Optional[str] = None
    endsAt: Optional[str] = None
    generatorURL: Optional[str] = None


class AlertmanagerWebhookPayload(BaseModel):
    receiver: Optional[str] = None
    status: str = "firing"
    alerts: List[AlertItem] = Field(default_factory=list)
    groupLabels: Dict[str, Any] = Field(default_factory=dict)
    commonLabels: Dict[str, Any] = Field(default_factory=dict)
    commonAnnotations: Dict[str, Any] = Field(default_factory=dict)
    externalURL: Optional[str] = None


@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    start_time = time.perf_counter()
    endpoint = request.url.path
    method = request.method

    try:
        response = await call_next(request)
        status_code = str(response.status_code)
    except Exception:
        status_code = "500"
        raise
    finally:
        duration = time.perf_counter() - start_time
        if endpoint != "/metrics":
            HTTP_REQUESTS_TOTAL.labels(
                method=method, endpoint=endpoint, status_code=status_code
            ).inc()
            HTTP_REQUEST_DURATION_SECONDS.labels(
                method=method, endpoint=endpoint
            ).observe(duration)

    return response


@app.get("/")
def root() -> Dict[str, str]:
    return {
        "service": os.getenv("APP_NAME", "ai-alert-monitor"),
        "environment": os.getenv("APP_ENV", "development"),
        "status": "running",
    }


@app.get("/health")
def health_check() -> Dict[str, str]:
    return {"status": "healthy"}


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/simulate-error")
def simulate_error() -> None:
    """Trigger an intentional HTTP 500 to test HighErrorRate alerts."""
    logger.error("Simulated HTTP 500 error triggered on /simulate-error")
    raise HTTPException(status_code=500, detail="Simulated internal server error")


@app.get("/simulate-latency")
def simulate_latency(seconds: float = 1.5) -> Dict[str, Any]:
    """Trigger intentional slow response to test HighLatency alerts."""
    bounded_seconds = min(max(seconds, 0.1), 5.0)
    time.sleep(bounded_seconds)
    return {"status": "delayed", "slept_seconds": bounded_seconds}


@app.post("/alert-webhook")
def alert_webhook(payload: AlertmanagerWebhookPayload) -> Dict[str, Any]:
    raw_alerts = [alert.model_dump() for alert in payload.alerts]

    for alert in raw_alerts:
        alertname = str(alert.get("labels", {}).get("alertname", "UnknownAlert"))
        status = str(alert.get("status", payload.status))
        ALERTS_RECEIVED_TOTAL.labels(alertname=alertname, status=status).inc()

    result = summarize_alerts(raw_alerts)
    mode = "gemini" if result["ai_enabled"] else "fallback"
    AI_SUMMARIES_TOTAL.labels(mode=mode).inc()

    logger.info(
        "=== ALERTMANAGER WEBHOOK RECEIVED (status=%s, count=%d, mode=%s) ===\n%s\n"
        "=====================================================================",
        payload.status,
        len(raw_alerts),
        mode,
        result["analysis"],
    )

    return {
        "received_alerts": len(raw_alerts),
        "webhook_status": payload.status,
        "ai_enabled": result["ai_enabled"],
        "model": result["model"],
        "analysis": result["analysis"],
    }
