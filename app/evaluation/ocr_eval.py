
def evaluate_ocr(confidence):
    confidence = float(confidence)
    quality = "good" if confidence >= 0.8 else "moderate" if confidence >= 0.5 else "poor"
    return {
        "ocr_confidence": round(confidence, 3),
        "ocr_quality": quality
    }
