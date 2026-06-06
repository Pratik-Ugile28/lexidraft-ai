
import fitz
import os
from app.ocr.preprocess import preprocess_image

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
        try:
            from paddleocr import PaddleOCR
            _ocr_instance = PaddleOCR(use_angle_cls=True, lang="en")
        except Exception as exc:
            raise RuntimeError(
                "PaddleOCR initialization failed. "
                "This may happen if the OCR model files are not available locally and network access is blocked. "
                "Please allow internet access or pre-download PaddleOCR models."
            ) from exc
    return _ocr_instance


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

            result = _get_ocr().ocr(processed_path)
            page_text_lines = []

            if result and result[0]:
                for line in result[0]:
                    text_line = line[1][0]
                    confidence = float(line[1][1])

                    page_text_lines.append(text_line)
                    page_scores.append(confidence)

            page_text = "\n".join(page_text_lines).strip()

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
