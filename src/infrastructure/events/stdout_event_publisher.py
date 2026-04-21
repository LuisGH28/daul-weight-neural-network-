import json
import time
from datetime import datetime
from pathlib import Path

LOG_FILE = Path("logs/events.log")
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]


def _format_log(event_type: str, data: dict) -> str:
    """
    Convierte eventos en logs legibles tipo producción
    """

    if event_type == "gen_start":
        return f"gen={data.get('gen')} pop={data.get('pop_size')}"

    if event_type == "individual_done":
        return f"ind={data.get('individual')} fitness={data.get('fitness')}"

    if event_type == "gen_end":
        return (
            f"best={data.get('best_fitness')} "
            f"top10={data.get('top10_mean')} "
            f"mean={data.get('pop_mean')}"
        )

    if event_type == "final_result":
        return (
            f"acc={data.get('mean_acc')} "
            f"std={data.get('std_acc')}"
        )

    if event_type == "epoch":
        return (
            f"epoch={data.get('epoch')} "
            f"correct={data.get('correct')}/{data.get('n')} "
            f"ce={data.get('ce')}"
        )

    # fallback genérico
    return json.dumps(data)


def emit(event_type: str, **kwargs) -> None:
    ts = time.time()

    # 🔹 Payload para SSE (NO TOCAR)
    payload = {
        "type": event_type,
        "ts": ts,
        **kwargs
    }

    line_json = json.dumps(payload)

    # 🔹 stdout → SSE
    print(line_json, flush=True)

    # 🔹 log tipo pro
    log_msg = _format_log(event_type, kwargs)
    log_line = f"[{_now()}] INFO  {event_type:<15} | {log_msg}"

    with LOG_FILE.open("a") as f:
        f.write(log_line + "\n")