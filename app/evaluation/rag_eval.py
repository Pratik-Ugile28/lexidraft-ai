
def evaluate_rag(evidence):
    if not evidence:
        return {
            "retrieval_quality": 0.0,
            "retrieved_count": 0,
            "grounding_score": 0.0,
            "notes": "No evidence retrieved."
        }

    scores = [item.get("score", 0.0) for item in evidence]
    avg_score = round(sum(scores) / len(scores), 3)
    return {
        "retrieval_quality": avg_score,
        "retrieved_count": len(evidence),
        "grounding_score": round(min(1.0, avg_score + 0.1), 3),
        "notes": "Based on average evidence similarity score."
    }
