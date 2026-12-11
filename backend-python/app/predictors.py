"""轻量时序预测：用近 N 小时车流量拟合趋势 + 周期性，输出未来小时预测。
生产环境可替换为 PyTorch/LightGBM 模型，接口保持不变。"""
import math
import random
import numpy as np
from sklearn.linear_model import LinearRegression

ROADS = ["长安街中段", "二环东路", "三环北路", "建国路", "中关村大街",
         "阜成门外大街", "京藏高速辅路", "朝阳门外大街"]


def _synthetic_history(hours: int) -> np.ndarray:
    """生成带早晚高峰的合成历史流量（后续替换为 TDengine 查询）"""
    xs = np.arange(hours)
    base = 1200
    peak = 4200 * np.exp(-((xs - 8) ** 2) / 10) + 3800 * np.exp(-((xs - 18) ** 2) / 12)
    noise = np.random.normal(0, 180, hours)
    return base + peak + noise


def predict_flow(hours: int = 24) -> dict:
    hist = _synthetic_history(max(hours, 24))
    xs = np.arange(len(hist)).reshape(-1, 1)
    model = LinearRegression().fit(xs, hist)
    future_x = np.arange(len(hist), len(hist) + hours).reshape(-1, 1)
    pred = model.predict(future_x)
    # 叠加小时周期性，让预测曲线更贴近真实早晚高峰
    cycle = np.array([
        4200 * math.exp(-((h % 24 - 8) ** 2) / 10)
        + 3800 * math.exp(-((h % 24 - 18) ** 2) / 12)
        for h in range(len(hist), len(hist) + hours)
    ])
    values = [max(0, round(float(v + c - 2600))) for v, c in zip(pred, cycle)]

    return {
        "hours": hours,
        "model": "LinearRegression + hourly seasonality",
        "predictions": values,
        "peak_hour": int(np.argmax(values)),
        "peak_value": max(values),
        "confidence": round(float(model.score(xs, hist)), 3),
    }


def analyze_congestion() -> dict:
    """区域拥堵画像：给大屏右侧区域态势图使用"""
    distribution = {
        "中心城区": round(random.uniform(35, 48), 1),
        "主干道": round(random.uniform(20, 30), 1),
        "快速路": round(random.uniform(14, 22), 1),
        "环路": round(random.uniform(10, 18), 1),
    }
    worst = random.sample(ROADS, 3)
    return {
        "distribution": distribution,
        "top_congested": [
            {"road": r, "index": round(random.uniform(1.8, 2.7), 2)} for r in worst
        ],
        "advice": "建议对拥堵指数 > 2.0 的路段启动信号配时优化与诱导屏播报。",
    }
