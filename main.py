from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from collections import deque
import time
import uuid

EMAIL = "23f1002312@ds.study.iitm.ac.in"

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

START_TIME = time.time()

# Keep the last 1000 log entries
logs = deque(maxlen=1000)

# Prometheus counter
REQUEST_COUNTER = Counter(
#    "http_requests_total",
#    "Total HTTP requests"

#    REQUEST_COUNTER = Counter(
    "http_requests",
    "Total HTTP requests"

)


@app.middleware("http")
async def metrics_and_logging(request: Request, call_next):
    REQUEST_COUNTER.inc()

    rid = str(uuid.uuid4())

    response = await call_next(request)

    logs.append({
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": rid
    })

    response.headers["X-Request-ID"] = rid

    return response


@app.get("/")
def root():
    return {"status": "running"}


@app.get("/work")
def work(n: int):
    # simulate K units of work
    total = 0
    for i in range(n):
        total += i

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/healthz")
def health():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/logs/tail")
def tail(limit: int = 10):
    limit = max(0, min(limit, len(logs)))
    return list(logs)[-limit:]


@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest().decode(),
        media_type=CONTENT_TYPE_LATEST
    )
