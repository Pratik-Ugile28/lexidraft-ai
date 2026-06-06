import json
import os
import pathlib

OUTPUT_DIR = "data/processed/ocr"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def _sanitize_filename(filename: str) -> str:
    base = os.path.basename(filename)
    name, _ = os.path.splitext(base)
    safe_name = "".join(c for c in name if c.isalnum() or c in "-_.")
    return safe_name or "document"


def save_ocr_output(filename: str, pages, confidence: float):
    safe_name = _sanitize_filename(filename)
    output_path = os.path.join(OUTPUT_DIR, f"{safe_name}.json")
    data = {
        "filename": filename,
        "confidence": confidence,
        "pages": pages
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return output_path


def load_ocr_output(filename: str):
    safe_name = _sanitize_filename(filename)
    output_path = os.path.join(OUTPUT_DIR, f"{safe_name}.json")

    if not pathlib.Path(output_path).exists():
        return None

    with open(output_path, "r", encoding="utf-8") as f:
        return json.load(f)
