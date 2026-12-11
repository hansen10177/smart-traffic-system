# Python 智能服务接入 SkyWalking（可选）

Python agent 不侵入代码，通过启动参数接入：

```bash
pip install apache-skywalking

sw-python run \
  --config SW_AGENT_NAME=python-ai \
  --config SW_OAP_ADDRESS=127.0.0.1:11800 \
  uvicorn app.main:app --host 0.0.0.0 --port 8000
```

接入后可在 SkyWalking UI 的 Service Mesh / 服务列表看到 `python-ai`，
与 `traffic-gateway`、`traffic-service` 形成完整跨语言调用链。

若不启用 SkyWalking，服务指标仍可通过 `/metrics` 由 Prometheus 抓取。
