#!/usr/bin/env bash
# SkyWalking 无侵入探针接入：所有 Java 服务通过此脚本启动即可被 APM 追踪
set -e
SW_AGENT="${SW_AGENT_PATH:-./skywalking-agent/skywalking-agent.jar}"
SW_OPTS="-javaagent:${SW_AGENT} \
  -Dskywalking.agent.service_name=traffic-service \
  -Dskywalking.collector.backend_service=${SW_OAP_ADDR:-127.0.0.1:11800}"

echo "Starting traffic-service with SkyWalking agent... ${SW_OPTS}"
java ${SW_OPTS} -jar traffic-service/target/traffic-service-1.0.0.jar

# 网关同样方式启动（修改 service_name 为 traffic-gateway）
# java -javaagent:${SW_AGENT} -Dskywalking.agent.service_name=traffic-gateway \
#   -Dskywalking.collector.backend_service=${SW_OAP_ADDR:-127.0.0.1:11800} \
#   -jar traffic-gateway/target/traffic-gateway-1.0.0.jar
