"""Python 智能服务：为 Java 主干提供拥堵预测与流量分析能力。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
import time
import os

from predictors import predict_flow, analyze_congestion

app = FastAPI(title="Smart Traffic AI Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

REQUESTS = Counter("ai_requests_total", "Total AI requests", ["endpoint"])
LATENCY = Histogram("ai_request_duration_seconds", "AI request latency", ["endpoint"])


@app.middleware("http")
async def observe(request, call_next):
    start = time.time()
    response = await call_next(request)
    REQUESTS.labels(request.url.path).inc()
    LATENCY.labels(request.url.path).observe(time.time() - start)
    return response


@app.get("/health")
def health():
    return {"status": "UP", "service": "python-ai"}


@app.get("/forecast")
def forecast(hours: int = 24):
    return predict_flow(hours)


@app.get("/congestion")
def congestion():
    return analyze_congestion()


@app.get("/summary")
def summary():
    """态势聚合：一次返回预测 + 拥堵画像，供 Java 服务聚合"""
    return {"forecast": predict_flow(12), "congestion": analyze_congestion()}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))
