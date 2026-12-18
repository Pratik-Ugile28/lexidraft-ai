
import json
import os
from datetime import datetime, timezone
from app.database.sqlite_db import insert_edit

EDIT_LOG_PATH = "data/edits/edits.jsonl"

os.makedirs("data/edits", exist_ok=True)

def save_edit(original, edited, analysis=None):
    timestamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    data = {
        "original": original,
        "edited": edited,
        "timestamp": timestamp,
        "analysis": analysis or {}
    }

    os.makedirs(os.path.dirname(EDIT_LOG_PATH), exist_ok=True)
    with open(EDIT_LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(data) + "\n")

    try:
        insert_edit(original, edited, timestamp, analysis)
    except Exception:
        pass

    return data
