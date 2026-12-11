# 智慧交通态势感知系统

以 Java + Python 为双主力语言的智慧交通全栈项目，覆盖**数据大屏 / 态势信息 / 地图展示**三大场景，并接入 **SkyWalking + Prometheus + Grafana** 全链路可观测体系。

当前交付形态：**可运行的大屏原型 + 完整后端工程骨架**（方案二 · 微服务中台版）。

> **零依赖可运行版（推荐先看这个）**：本机无 Maven / Docker，因此提供了 Python 标准库后端
> `backend-python/standalone_server.py`，`python backend-python/standalone_server.py` 一条命令启动，
> 前端会自动探测 `:8000` 并切换为真实 API（不启动则用内置模拟数据）。
> 一键脚本：`bash start.sh`（后端起在后文，浏览器打开 `frontend/index.html`）。

---

## 一、目录结构

```
superSen/
├── frontend/index.html          # 大屏原型（单文件，开箱即用）
├── backend-java/                # Java 微服务（Spring Boot 3 + Spring Cloud Alibaba）
│   ├── pom.xml                  # 父工程，统一版本管理
│   ├── traffic-common/          # 公共 DTO：RoadStatus / TrafficEvent / ApiResponse
│   ├── traffic-gateway/         # 网关：路由 /api/traffic、/api/ai
│   ├── traffic-service/         # 业务服务：REST + WebSocket 实时推送
│   └── start-with-apm.sh        # SkyWalking javaagent 启动脚本
├── backend-python/              # Python 智能服务（FastAPI）
│   ├── app/main.py              # /forecast /congestion /summary /metrics
│   ├── app/predictors.py        # 车流预测 + 拥堵画像
│   ├── requirements.txt
│   └── Dockerfile
└── infra/                       # APM 与基础设施
    ├── prometheus.yml
    └── grafana/datasources/datasource.yml
```

---

## 二、三种启动方式

### 方式 1：纯前端原型（最快，零依赖）
直接在浏览器打开 `frontend/index.html`（或用任意静态服务器）。
地图、图表、指标、事件流均由内置模拟数据驱动，每 4–6 秒动态刷新。
> 地图使用腾讯地图 GL JS 官方代理模式，**无需自行申请 key**；坐标为 GCJ-02。

### 方式 2：本地双服务联调
```bash
# 终端 1：Python 智能服务
cd backend-python
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 终端 2：Java 业务服务（需 JDK 17 + Maven）
cd backend-java
mvn clean package -DskipTests
java -jar traffic-service/target/traffic-service-1.0.0.jar

# 终端 3：网关
java -jar traffic-gateway/target/traffic-gateway-1.0.0.jar
```
联调时把 `frontend/index.html` 顶部的 `CONFIG.USE_MOCK` 改为 `false`，
并按需把 `WS` 指向 `ws://localhost:8080/ws/traffic`（经网关）。

### 方式 3：一键容器化（完整栈）
```bash
cd infra
docker compose up -d
```
拉起 Nacos / Redis / Kafka / TDengine / Elasticsearch / SkyWalking OAP+UI /
Prometheus / Grafana，再把 Java 与 Python 服务接入同一网络。
各服务镜像与端口见第六节。访问：SkyWalking UI `http://localhost:8088`、
Grafana `http://localhost:3000`（默认账号 admin / admin123）、Prometheus `http://localhost:9090`。

---

## 三、接口契约

| 方法 | 路径 | 说明 | 提供方 |
|---|---|---|---|
| GET | `/api/traffic/snapshot` | 大屏态势总览（车辆数、均速、拥堵指数、告警、路段列表） | Java |
| GET | `/api/traffic/roads` | 地图路段着色数据 | Java |
| GET | `/api/traffic/events` | 实时事件流 | Java |
| GET | `/api/traffic/forecast?hours=24` | 聚合 Python 预测的拥堵趋势 | Java → Python |
| WS | `/ws/traffic` | 每 3 秒推送态势快照 | Java |
| GET | `/api/ai/forecast?hours=24` | 车流预测 | Python |
| GET | `/api/ai/congestion` | 区域拥堵画像 | Python |
| GET | `/api/ai/summary` | 预测 + 画像聚合 | Python |
| GET | `/actuator/prometheus` | JVM / 网关指标 | Java |
| GET | `/metrics` | AI 服务指标 | Python |

---

## 四、APM 接入说明

- **SkyWalking**：Java 通过 `start-with-apm.sh` 的 `-javaagent` 无侵入接入；
  Python 通过 `sw-python run` 接入。UI 地址 `http://localhost:8088`。
- **Prometheus**：抓取 Java actuator 与 Python `/metrics`，配置见 `infra/prometheus.yml`。
- **Grafana**：数据源已预置 Prometheus + SkyWalking，地址 `http://localhost:3000`。
- **Arthas**：Java 服务在线诊断（无需重启）：
  ```bash
  java -jar arthas-boot.jar
  # 常用：dashboard / trace com.smartsen.traffic.controller.TrafficController forecast / watch 参数返回值
  ```
- 日志模板已带 `%traceId`，与 SkyWalking 链路 ID 对齐，可从告警反查整条调用链。

---

## 五、双语言分工

- **Java**：业务主干、高并发接入、事务、WebSocket 推送、网关路由与限流。
- **Python**：数据分析、拥堵预测、区域画像，通过 REST 暴露能力，由 Java 聚合后统一出给大屏。

---

## 六、基础设施端口表

| 组件 | 端口 |
|---|---|
| traffic-gateway | 8080 |
| traffic-service | 8081 |
| python-ai | 8000 |
| Nacos | 8848 / 9848 |
| Redis | 6379 |
| Kafka | 9092 |
| TDengine | 6030 / 6041 |
| Elasticsearch | 9200 |
| SkyWalking OAP / UI | 11800 / 12800 / 8088 |
| Prometheus | 9090 |
| Grafana | 3000 |

---

## 七、后续演进（方案三方向）

当数据量达到城市级、需要秒级态势时：
- 用 **Kafka + Flink / PyFlink** 替换定时轮询，实现实时路段聚合；
- TDengine 承载车流时序，Elasticsearch 承载事件检索；
- APM 统一到 **OpenTelemetry** 标准，日志走 Loki；
- 前端大屏通过 WebSocket 消费 Flink 实时结果。
