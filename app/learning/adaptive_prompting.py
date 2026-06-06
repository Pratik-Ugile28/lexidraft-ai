
import json
import os


def build_preferences():
    preferences = []
    edits_file = "data/edits/edits.jsonl"

    if os.path.exists(edits_file):
        with open(edits_file, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    item = json.loads(line)
                    for pref in item.get("analysis", {}).get("preferences", []):
                        if pref not in preferences:
                            preferences.append(pref)
                except json.JSONDecodeError:
                    continue

    if not preferences:
        preferences = [
            "Prefer exact dates",
            "Avoid uncertain wording",
            "Use concise summaries"
        ]

    return preferences
