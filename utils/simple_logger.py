"""utils/simple_logger.py

Lightweight logging utility that writes JSON lines and small JSON artifacts
to a `logs/` directory. Designed for experiment bookkeeping and quick
inspection; not a full observability stack.
"""
import os
import json
from datetime import datetime


class SimpleLogger:
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)

    def _path(self, name: str):
        return os.path.join(self.log_dir, name)

    def log(self, event_type: str, payload: dict):
        """Append a JSON line to a file named after event_type."""
        p = self._path(f"{event_type}.jsonl")
        record = {"ts": datetime.utcnow().isoformat() + "Z", "payload": payload}
        with open(p, "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")

    def save_json(self, filename: str, obj):
        p = self._path(filename)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2)
