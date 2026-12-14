import logging
import os

import requests

from src import config

logger = logging.getLogger("pipeline")


def setup_logging():
    config.LOGS.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s | %(message)s",
        handlers=[logging.StreamHandler(), logging.FileHandler(config.LOGS / "pipeline.log")],
    )


def send_alert(message: str) -> bool:
    """Selalu dicatat di alerts.log; dikirim ke webhook Discord bila diisi."""
    config.LOGS.mkdir(parents=True, exist_ok=True)
    with open(config.LOGS / "alerts.log", "a", encoding="utf-8") as f:
        f.write(message + "\n")
    logger.error("ALERT: %s", message)
    url = os.getenv("DISCORD_WEBHOOK_URL", "")
    if not url:
        return False
    try:
        requests.post(url, json={"content": message[:1900]}, timeout=10).raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.warning("Webhook gagal terkirim: %s", type(exc).__name__)
        return False


def airflow_failure_callback(context):
    ti = context["ti"]
    send_alert(f"GAGAL dag={ti.dag_id} task={ti.task_id} run={ti.run_id} error={context.get('exception')}")
