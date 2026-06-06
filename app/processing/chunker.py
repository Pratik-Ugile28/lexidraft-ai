
import re
from config import CHUNK_SIZE, CHUNK_OVERLAP


def clean_text(text):
    text = text.replace("\r", "\n")
    text = re.sub(r"[\t\u000b\u000c]+", " ", text)
    text = re.sub(r" {2,}", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()


def chunk_text(pages, source_document):
    chunks = []

    for page in pages:
        page_text = clean_text(page.get("text", ""))
        page_number = page.get("page")

        if not page_text:
            continue

        start = 0
        chunk_index = 0

        while start < len(page_text):
            end = start + CHUNK_SIZE
            chunk_text_value = page_text[start:end].strip()

            if chunk_text_value:
                chunk_id = f"{source_document}_p{page_number}_c{chunk_index}"
                chunks.append({
                    "chunk_id": chunk_id,
                    "text": chunk_text_value,
                    "metadata": {
                        "chunk_id": chunk_id,
                        "page_number": page_number,
                        "source_document": source_document
                    }
                })

            start += CHUNK_SIZE - CHUNK_OVERLAP
            chunk_index += 1

    return chunks
