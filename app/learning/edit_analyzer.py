
import re

DATE_PATTERN = re.compile(
    r"\b(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b",
    re.IGNORECASE
)
WEAK_TERMS = ["may", "might", "could", "possibly", "seems", "appears", "likely", "unclear", "perhaps", "suggests"]


def _count_matches(text, pattern):
    return len(pattern.findall(text)) if text else 0


def _contains_bullets(text):
    return bool(re.search(r"^\s*[-*•] ", text, re.MULTILINE))


def _count_weak_terms(text):
    if not text:
        return 0
    lowered = text.lower()
    return sum(lowered.count(term) for term in WEAK_TERMS)


def analyze_edit(original, edited):
    change_in_length = len(edited) - len(original)
    preferences = []

    if _contains_bullets(edited) and not _contains_bullets(original):
        preferences.append("Prefer bullet summaries")

    original_dates = _count_matches(original, DATE_PATTERN)
    edited_dates = _count_matches(edited, DATE_PATTERN)
    if edited_dates > original_dates:
        preferences.append("Include exact dates when available")

    original_weak = _count_weak_terms(original)
    edited_weak = _count_weak_terms(edited)
    if edited_weak < original_weak:
        preferences.append("Avoid uncertain or hedged wording")

    if change_in_length > 0:
        preferences.append("Provide more detail when it improves clarity")
    elif change_in_length < 0:
        preferences.append("Prefer concise wording")

    return {
        "change_in_length": change_in_length,
        "improved": change_in_length >= 0,
        "preferences": list(dict.fromkeys(preferences))
    }
