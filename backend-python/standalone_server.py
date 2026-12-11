#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""智慧交通后端 - 零依赖可运行版。
仅用 Python 标准库，无需 pip / Maven / Docker。
提供 REST 接口与 Prometheus 风格指标，供大屏消费。
"""
import json
import math
import random
import time
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

PORT = 8000
ROADS = ["长安街中段", "二环东路", "三环北路", "建国路",
         "中关村大街", "阜成门外大街", "京藏高速辅路", "朝阳门外大街"]
EVENT_TYPES = [("交通事故", "#ef4444"), ("道路施工", "#f59e0b"),
               ("车辆抛锚", "#a78bfa"), ("拥堵播报", "#f472b6")]
BASE_LAT, BASE_LNG = 39.9087, 116.3975

_stats = {"requests": 0, "errors": 0}
_start = time.time()


def r2(v):
    return round(v, 2)


class TrafficEngine:
    def __init__(self):
        self.roads = []
        for i, name in enumerate(ROADS):
            self.roads.append({
                "roadId": "R%d" % (i + 1), "roadName": name, "level": "smooth",
                "congestionIndex": 1.0 + random.random() * 0.4,
                "avgSpeed": 50.0, "lat": BASE_LAT + (i - 4) * 0.006,
                "lng": BASE_LNG + (i - 4) * 0.02,
            })

    def snapshot(self):
        for road in self.roads:
            idx = max(1.0, min(3.2, road["congestionIndex"] + (random.random() - 0.5) * 0.3))
            road["congestionIndex"] = r2(idx)
            road["avgSpeed"] = r2(max(12, 62 - idx * 16))
            road["level"] = "jam" if idx > 2 else "slow" if idx > 1.5 else "smooth"
        avg_idx = sum(x["congestionIndex"] for x in self.roads) / len(self.roads)
        avg_speed = sum(x["avgSpeed"] for x in self.roads) / len(self.roads)
        return {
            "vehicles": random.randint(8200, 9200),
            "avgSpeed": r2(avg_speed),
            "congestionIndex": r2(avg_idx),
            "alarms": random.randint(1, 15),
            "roads": [dict(x) for x in self.roads],
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }

    def roads_payload(self):
        return self.snapshot()["roads"]

    def events(self, size=8):
        out = []
        for _ in range(size):
            t, c = random.choice(EVENT_TYPES)
            out.append({
                "type": t, "color": c,
                "roadName": random.choice(ROADS),
                "lat": BASE_LAT + (random.random() - 0.5) * 0.1,
                "lng": BASE_LNG + (random.random() - 0.5) * 0.18,
                "status": "已派单处置",
                "occurredAt": datetime.now().strftime("%H:%M:%S"),
            })
        return out

    def forecast(self, hours=24):
        vals = []
        for h in range(hours):
            hour = (datetime.now().hour + h) % 24
            peak = 4200 * math.exp(-((hour - 8) ** 2) / 10) + 3800 * math.exp(-((hour - 18) ** 2) / 12)
            vals.append(max(0, round(1200 + peak + random.uniform(-180, 180))))
        return {
            "hours": hours, "model": "standard-library seasonal trend",
            "predictions": vals,
            "peakHour": vals.index(max(vals)),
            "peakValue": max(vals),
        }

    def congestion(self):
        d = {"中心城区": random.uniform(35, 48), "主干道": random.uniform(20, 30),
             "快速路": random.uniform(14, 22), "环路": random.uniform(10, 18)}
        total = sum(d.values())
        return {"distribution": {k: r2(v / total * 100) for k, v in d.items()},
                "topCongested": [{"road": r, "index": r2(random.uniform(1.8, 2.7))}
                                 for r in random.sample(ROADS, 3)],
                "advice": "建议对拥堵指数 > 2.0 的路段启动信号配时优化与诱导屏播报。"}


ENGINE = TrafficEngine()


class Handler(BaseHTTPRequestHandler):
    server_version = "TrafficStandalone/1.0"

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self._send(204, "")

    def do_GET(self):
        _stats["requests"] += 1
        u = urlparse(self.path)
        path, qs = u.path, parse_qs(u.query)
        try:
            if path == "/health":
                body = {"status": "UP", "service": "traffic-standalone",
                        "uptimeSeconds": int(time.time() - _start)}
            elif path == "/api/traffic/snapshot":
                body = ENGINE.snapshot()
            elif path == "/api/traffic/roads":
                body = ENGINE.roads_payload()
            elif path == "/api/traffic/events":
                body = ENGINE.events(int(qs.get("size", ["8"])[0]))
            elif path in ("/api/traffic/forecast", "/api/ai/forecast"):
                body = ENGINE.forecast(int(qs.get("hours", ["24"])[0]))
            elif path in ("/api/ai/congestion", "/api/traffic/congestion"):
                body = ENGINE.congestion()
            elif path == "/api/ai/summary":
                body = {"forecast": ENGINE.forecast(12), "congestion": ENGINE.congestion()}
            elif path == "/metrics":
                text = ("# HELP traffic_up Service status\ntraffic_up 1\n"
                        "# HELP traffic_requests_total Requests served\ntraffic_requests_total %d\n"
                        "# HELP traffic_errors_total Errors\ntraffic_errors_total %d\n"
                        "# HELP traffic_uptime_seconds Uptime\ntraffic_uptime_seconds %d\n"
                        % (_stats["requests"], _stats["errors"], int(time.time() - _start)))
                self._send(200, text, "text/plain; version=0.0.4")
                return
            else:
                _stats["errors"] += 1
                self._send(404, {"error": "not found", "path": path})
                return
            self._send(200, json.dumps(body, ensure_ascii=False))
        except Exception as exc:
            _stats["errors"] += 1
            self._send(500, json.dumps({"error": str(exc)}))


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print("Smart Traffic standalone backend listening on http://0.0.0.0:%d" % PORT)
    print("  health   -> http://127.0.0.1:%d/health" % PORT)
    print("  snapshot -> http://127.0.0.1:%d/api/traffic/snapshot" % PORT)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
