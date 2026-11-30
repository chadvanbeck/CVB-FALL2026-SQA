import json
from datetime import datetime, timezone
from functools import wraps
from pathlib import Path

LOG_FILE = Path(__file__).parent / "evidence" / "forensics.jsonl"


def save_log(name, status, error=""):
    LOG_FILE.parent.mkdir(exist_ok=True)
    record = {
        "time": datetime.now(timezone.utc).isoformat(),
        "function": name,
        "status": status,
    }
    if error:
        record["error"] = error
    try:
        with LOG_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")
    except OSError:
        pass


def forensic_trace(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        name = function.__module__ + "." + function.__name__
        save_log(name, "started")
        try:
            result = function(*args, **kwargs)
            save_log(name, "finished")
            return result
        except Exception as error:
            save_log(name, "error", type(error).__name__)
            raise

    return wrapper
