#!/usr/bin/env bash
# 智慧交通系统 - 一键启动（零依赖版）
# 启动后端（Python 标准库）并在浏览器打开大屏
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
echo "Starting backend..."
python "$ROOT/backend-python/standalone_server.py" &
BACKEND_PID=$!
trap "kill $BACKEND_PID 2>/dev/null || true" EXIT
sleep 1
echo "Backend PID: $BACKEND_PID"
echo "Open frontend/index.html in your browser (auto-detects backend at :8000)"
echo "Press Ctrl+C to stop."
wait $BACKEND_PID
