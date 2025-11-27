# app/core/datadog_client.py
from datadog import initialize, statsd
import os

# 从环境变量读取 Datadog 凭据（安全！）
DD_API_KEY = os.getenv("DATADOG_API_KEY")
DD_APP_KEY = os.getenv("DATADOG_APP_KEY")

if DD_API_KEY and DD_APP_KEY:
    initialize(api_key=DD_API_KEY, app_key=DD_APP_KEY)
    print("✅ Datadog initialized")
else:
    print("⚠️ DATADOG_API_KEY or DATADOG_APP_KEY not set. Metrics disabled.")

def send_metrics(metrics: dict, tags: list = None):
    """
    上报指标到 Datadog
    示例: send_metrics({"blur_score": 142.5, "confidence": 0.82}, ["corruption:fog"])
    """
    if not (DD_API_KEY and DD_APP_KEY):
        return False

    for metric_name, value in metrics.items():
        statsd.gauge(f"edgeguard.{metric_name}", value, tags=tags)
    return True