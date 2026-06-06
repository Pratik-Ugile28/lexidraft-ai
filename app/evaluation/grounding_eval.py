
def evaluate_grounding(summary_structured):
    if not summary_structured:
        return {
            "supported_claims": 0.0,
            "evidence_reference_count": 0,
            "notes": "No structured summary available."
        }

    references = summary_structured.get("evidence_references") or []
    if summary_structured.get("case_summary") == "Insufficient evidence found.":
        return {
            "supported_claims": 0.0,
            "evidence_reference_count": len(references),
            "notes": "Insufficient evidence in summary."
        }

    score = min(1.0, 0.15 * len(references) + 0.2)
    return {
        "supported_claims": round(score, 3),
        "evidence_reference_count": len(references),
        "notes": "Based on number of evidence references in the generated summary."
    }
