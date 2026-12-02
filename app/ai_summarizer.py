import logging
import os
from typing import Any, Dict, List

from google import genai
from google.genai import types

logger = logging.getLogger("ai-alert-monitor.summarizer")


def build_prompt(alerts: List[Dict[str, Any]]) -> str:
    """Format Alertmanager alert objects into a concise structured prompt."""
    lines = [
        "You are an on-call Site Reliability Engineer (SRE).",
        "Analyze the following Prometheus Alertmanager alert payload and respond in 3 short "
        "bullet points:\n"
        "1. Summary: What is happening right now.\n"
        "2. Probable Cause: Most likely technical root cause.\n"
        "3. Suggested Fix: Immediate actionable remediation steps.\n",
        "Alerts:",
    ]
    for idx, alert in enumerate(alerts, start=1):
        status = alert.get("status", "unknown")
        labels = alert.get("labels", {})
        annotations = alert.get("annotations", {})
        starts_at = alert.get("startsAt", "unknown")
        lines.append(
            f"- Alert #{idx}: status={status}, labels={labels}, "
            f"annotations={annotations}, startsAt={starts_at}"
        )
    return "\n".join(lines)


def _fallback_response(alerts: List[Dict[str, Any]], reason: str) -> Dict[str, Any]:
    """Return a deterministic fallback summary when Gemini is unavailable."""
    alert_names = [a.get("labels", {}).get("alertname", "UnknownAlert") for a in alerts]
    summary = (
        f"[Fallback Analysis - AI Unavailable ({reason})] "
        f"Received {len(alerts)} alert(s): {', '.join(alert_names)}. "
        "Probable Cause: Service degradation, resource exhaustion, or scrape target unreachable. "
        "Suggested Fix: Inspect container logs (`docker compose logs`), check `/health` and "
        "`/metrics`, and verify host memory/CPU usage."
    )
    return {
        "ai_enabled": False,
        "model": None,
        "analysis": summary,
    }


def summarize_alerts(alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Call Gemini via google-genai SDK to analyze alerts, with multi-model fallback."""
    if not alerts:
        return {
            "ai_enabled": False,
            "model": None,
            "analysis": "No alerts present in webhook payload.",
        }

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    primary_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip() or "gemini-3.5-flash"

    if not api_key or api_key == "your_gemini_api_key_here":
        logger.warning("GEMINI_API_KEY is missing or placeholder; returning fallback analysis.")
        return _fallback_response(alerts, "missing API key")

    prompt = build_prompt(alerts)
    candidate_models = list(
        dict.fromkeys([primary_model, "gemini-3.5-flash", "gemini-3.5-flash-lite"])
    )

    last_error = "unknown error"
    for candidate in candidate_models:
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=candidate,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.2,
                    max_output_tokens=300,
                ),
            )
            text = (response.text or "").strip()
            if text:
                return {
                    "ai_enabled": True,
                    "model": candidate,
                    "analysis": text,
                }
            last_error = "empty model response"
        except Exception as exc:
            logger.warning("Model %s failed (%s), trying next fallback...", candidate, exc)
            last_error = f"API error: {type(exc).__name__}"

    logger.error("All Gemini candidate models failed: %s", last_error)
    return _fallback_response(alerts, last_error)
