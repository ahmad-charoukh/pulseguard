"""PulseGuard learning starter: fixed-target service checks and observability."""
import html
import json
import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from prometheus_client import Counter, Histogram, CONTENT_TYPE_LATEST, generate_latest

app = FastAPI(title="PulseGuard", docs_url=None, redoc_url=None, openapi_url=None)
REQUESTS = Counter("pulseguard_http_requests_total", "HTTP requests", ["route", "status"])
LATENCY = Histogram("pulseguard_http_request_duration_seconds", "HTTP request duration", ["route"])
CHECKS = Counter("pulseguard_checks_total", "Service check outcomes", ["service", "outcome"])
logger = logging.getLogger("pulseguard")
logger.setLevel(logging.INFO)
logger.propagate = False
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    if os.getenv("PULSEGUARD_LOG_FILE"):
        file_handler = logging.FileHandler(os.environ["PULSEGUARD_LOG_FILE"], encoding="utf-8")
        file_handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(file_handler)


def log(level, event, **fields):
    logger.log(level, json.dumps({"timestamp": datetime.now(timezone.utc).isoformat(),
        "level": logging.getLevelName(level), "event": event, "owner": os.getenv("PULSEGUARD_OWNER", "ESOF401 lab"), **fields}))


# Only operator-controlled targets; no public arbitrary-URL input or redirects.
BASE = os.getenv("PULSEGUARD_BASE_URL", "http://127.0.0.1:8000")
TARGETS = {"Health service": BASE + "/health", "Missing route (demo)": BASE + "/missing-demo",
           "Unavailable service (demo)": "http://127.0.0.1:1/"}


@app.middleware("http")
async def observe(request: Request, call_next):
    started = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        if request.url.path != "/metrics":
            route = request.scope.get("route")
            route_name = getattr(route, "path", "unmatched")
            elapsed = time.perf_counter() - started
            REQUESTS.labels(route_name, str(status)).inc()
            LATENCY.labels(route_name).observe(elapsed)
            log(logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO,
                "http_request", route=route_name, status=status, duration_ms=round(elapsed*1000, 2))


@app.get("/", response_class=HTMLResponse)
def home():
    return Path(__file__).with_name("index.html").read_text(encoding="utf-8").replace("__OWNER__", html.escape(os.getenv("PULSEGUARD_OWNER", "ESOF401 lab")))


@app.get("/health")
def health():
    return {"status": "ok", "service": "PulseGuard"}


def probe(name, url):
    started = time.perf_counter()
    status = None
    try:
        with httpx.Client(timeout=2.0, follow_redirects=False, trust_env=False) as client:
            response = client.get(url)
        status = response.status_code
        outcome = "online" if 200 <= status < 300 else "http_error"
    except httpx.RequestError:
        outcome = "unreachable"
    duration = round((time.perf_counter() - started)*1000, 2)
    CHECKS.labels(name, outcome).inc()
    level = {"online": logging.INFO, "http_error": logging.WARNING, "unreachable": logging.ERROR}[outcome]
    log(level, "service_check", service=name, outcome=outcome, status=status, duration_ms=duration)
    return {"service": name, "status": status, "outcome": outcome, "duration_ms": duration}


@app.get("/api/checks")
def checks():
    return {"checks": [probe(name, url) for name, url in TARGETS.items()]}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), headers={"Content-Type": CONTENT_TYPE_LATEST})
