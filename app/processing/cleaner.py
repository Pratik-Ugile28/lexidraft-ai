"""Post-OCR text cleaning and normalization helpers."""

import re

# Matches single unbroken all-caps/alphanumeric tokens of 22+ chars (typical watermark bleed)
_LONG_GIBBERISH_RE = re.compile(r"^[A-Z0-9]{22,}$")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
_COLON_SPACE_RE = re.compile(r"\s*:\s*")


def clean_ocr_text(text: str) -> str:
    """Normalize spacing and drop obvious OCR watermark noise while preserving table rows."""
    if not text:
        return ""

    cleaned_lines = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        # Drop single-token long gibberish lines (e.g. merged watermark text)
        if _LONG_GIBBERISH_RE.match(line):
            continue

        # Preserve explicit column separators (" | ") while normalizing spaces inside cells
        cells = [
            _MULTI_SPACE_RE.sub(" ", _COLON_SPACE_RE.sub(": ", cell.strip())).strip()
            for cell in line.split("|")
        ]
        cells = [c for c in cells if c]
        if not cells:
            continue

        cleaned_lines.append(" | ".join(cells))

    return "\n".join(cleaned_lines)
