
import pymupdf as fitz
import os
from statistics import median
from app.ocr.preprocess import preprocess_image
from app.processing.cleaner import clean_ocr_text

_ocr_instance = None

def _get_text_from_pdf_page(page):
    text = page.get_text("text")
    if text:
        normalized = text.strip()
        if len(normalized.split()) >= 5:
            return normalized
    return None


def _get_ocr():
    """Lazy-load PaddleOCR instance on first use."""
    global _ocr_instance
    if _ocr_instance is None:
        os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
        os.environ["FLAGS_use_mkldnn"] = "0"
        try:
            from paddleocr import PaddleOCR
            _ocr_instance = PaddleOCR(lang="en", enable_mkldnn=False)
        except Exception as exc:
            raise RuntimeError(
                "PaddleOCR initialization failed. "
                "This may happen if the OCR model files are not available locally and network access is blocked. "
                "Please allow internet access or pre-download PaddleOCR models."
            ) from exc
    return _ocr_instance


def _extract_box_bounds(box):
    """Return (x_min, x_max, y_center, height) from [x1, y1, x2, y2] or polygon points."""
    try:
        if len(box) == 4 and all(isinstance(v, (int, float)) or hasattr(v, "__int__") for v in box):
            x1, y1, x2, y2 = float(box[0]), float(box[1]), float(box[2]), float(box[3])
            return min(x1, x2), max(x1, x2), (y1 + y2) / 2.0, max(1.0, abs(y2 - y1))
        xs = [float(pt[0]) for pt in box]
        ys = [float(pt[1]) for pt in box]
        return min(xs), max(xs), (min(ys) + max(ys)) / 2.0, max(1.0, max(ys) - min(ys))
    except Exception:
        return None


def _group_spans_into_lines(spans):
    """Group (x_min, x_max, y_center, height, text) spans into reading-order lines."""
    if not spans:
        return []

    heights = [s[3] for s in spans if s[3] > 0]
    row_tol = max(10.0, 0.55 * median(heights)) if heights else 12.0

    # Sort top-to-bottom first, then group by y_center proximity
    spans_sorted = sorted(spans, key=lambda s: (s[2], s[0]))
    rows = []
    current_row = [spans_sorted[0]]
    current_y = spans_sorted[0][2]

    for span in spans_sorted[1:]:
        if abs(span[2] - current_y) <= row_tol:
            current_row.append(span)
            current_y = sum(s[2] for s in current_row) / len(current_row)
        else:
            rows.append(current_row)
            current_row = [span]
            current_y = span[2]
    rows.append(current_row)

    lines = []
    for row in rows:
        row.sort(key=lambda s: s[0])
        parts = [row[0][4]]
        prev_x_max = row[0][1]
        prev_h = row[0][3]
        for x_min, x_max, _, h, text in row[1:]:
            gap = x_min - prev_x_max
            sep = " | " if gap > max(15.0, 0.8 * max(prev_h, h)) else " "
            parts.append(sep + text)
            prev_x_max = max(prev_x_max, x_max)
            prev_h = h
        lines.append("".join(parts).strip())
    return lines


def _parse_ocr_page_result(page_result, min_confidence=0.45):
    """Extract (lines, scores) from PaddleOCR 3.x OCRResult or legacy 2.x output."""
    if not page_result:
        return [], []

    if isinstance(page_result, dict) or (
        hasattr(page_result, "get") and "rec_texts" in page_result
    ):
        texts = page_result.get("rec_texts") or []
        scores = page_result.get("rec_scores") or []
        boxes = page_result.get("rec_boxes")
        if boxes is None or len(boxes) != len(texts):
            boxes = page_result.get("rec_polys")

        filtered_scores = []
        spans = []
        plain_lines = []

        for idx, raw_text in enumerate(texts):
            text = str(raw_text).strip()
            if not text:
                continue
            score = float(scores[idx]) if idx < len(scores) else 1.0
            if score < min_confidence:
                continue
            filtered_scores.append(score)
            plain_lines.append(text)

            if boxes is not None and idx < len(boxes):
                bounds = _extract_box_bounds(boxes[idx])
                if bounds is not None:
                    spans.append((*bounds, text))

        if spans and len(spans) == len(plain_lines):
            return _group_spans_into_lines(spans), filtered_scores
        return plain_lines, filtered_scores

    lines = []
    scores = []
    for line in page_result:
        if isinstance(line, (list, tuple)) and len(line) >= 2 and isinstance(line[1], (list, tuple)):
            text = str(line[1][0]).strip()
            score = float(line[1][1])
            if text and score >= min_confidence:
                lines.append(text)
                scores.append(score)
    return lines, scores


def extract_text_from_pdf(pdf_path):
    document = fitz.open(pdf_path)

    pages = []
    page_confidences = []

    for i in range(len(document)):
        page = document.load_page(i)
        page_text = _get_text_from_pdf_page(page)
        page_scores = []
        image_path = None
        processed_path = None

        if page_text is None:
            pix = page.get_pixmap()
            image_path = f"temp_page_{i}.png"
            pix.save(image_path)

            processed_path = preprocess_image(image_path)

            ocr_engine = _get_ocr()
            result = (
                ocr_engine.predict(processed_path)
                if hasattr(ocr_engine, "predict")
                else ocr_engine.ocr(processed_path)
            )
            page_text_lines, page_scores = _parse_ocr_page_result(result[0] if result else None)

            page_text = clean_ocr_text("\n".join(page_text_lines))

        page_confidence = 1.0 if page_text and page_scores == [] else (sum(page_scores) / len(page_scores) if page_scores else 0)
        page_confidences.append(page_confidence)

        pages.append({
            "page": i + 1,
            "text": page_text or "",
            "confidence": round(page_confidence, 3)
        })

        if image_path and os.path.exists(image_path):
            os.remove(image_path)
        if processed_path and os.path.exists(processed_path):
            os.remove(processed_path)

    overall_confidence = sum(page_confidences) / len(page_confidences) if page_confidences else 0

    return pages, round(overall_confidence, 3)
