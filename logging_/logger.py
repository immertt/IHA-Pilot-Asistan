import json
from datetime import datetime
from pathlib import Path

LOG_PATH = Path(__file__).resolve().parent.parent / "logs" / "command_log.jsonl"


def log_entry(command: str, tool_name: str | None, params: dict | None,
              validation_reason: str, success: bool, result_message: str,
              step: int = 1) -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    entry = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "step": step,
        "command": command,
        "tool_name": tool_name,
        "params": params,
        "validation_reason": validation_reason,
        "success": success,
        "result_message": result_message,
    }

    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")