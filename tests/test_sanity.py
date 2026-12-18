import json
from pathlib import Path

import pytest

from app.ocr import ocr_store
from app.processing.chunker import chunk_text
from app.retrieval import retriever
from app.generation import generator
from app.learning import edit_capture


def test_ocr_store_save_load(tmp_path, monkeypatch):
    monkeypatch.setattr(ocr_store, "OUTPUT_DIR", str(tmp_path))
    output_path = ocr_store.save_ocr_output("sample.pdf", [{"page": 1, "text": "Hello world"}], 0.91)

    assert Path(output_path).exists()

    loaded = ocr_store.load_ocr_output("sample.pdf")
    assert loaded["filename"] == "sample.pdf"
    assert loaded["confidence"] == 0.91
    assert loaded["pages"][0]["text"] == "Hello world"


def test_chunk_text_splits_and_preserves_metadata():
    pages = [{"page": 1, "text": "A" * 600}]
    chunks = chunk_text(pages, "doc1")

    assert len(chunks) == 2
    assert chunks[0]["metadata"]["page_number"] == 1
    assert chunks[0]["metadata"]["source_document"] == "doc1"
    assert chunks[0]["metadata"]["chunk_id"] == "doc1_p1_c0"


def test_retriever_distance_to_score():
    assert retriever._distance_to_score(0.0) == 1.0
    assert retriever._distance_to_score(0.5) == 0.5
    assert retriever._distance_to_score(1.2) == 0.0


def test_retrieve_chunks_delegates_to_collection(monkeypatch):
    fake_results = {
        "documents": [["chunk one", "chunk two"]],
        "metadatas": [[
            {"chunk_id": "doc1_p1_c0", "page_number": 1, "source_document": "doc1"},
            {"chunk_id": "doc1_p1_c1", "page_number": 1, "source_document": "doc1"}
        ]],
        "distances": [[0.1, 0.4]]
    }

    monkeypatch.setattr(retriever, "generate_embedding", lambda query: [0.0])

    class DummyCollection:
        def query(self, **kwargs):
            return fake_results

    monkeypatch.setattr(retriever, "_get_collection", lambda: DummyCollection())
    evidence = retriever.retrieve_chunks("test query")

    assert evidence[0]["chunk"] == "chunk one"
    assert evidence[0]["source_document"] == "doc1"
    assert evidence[0]["score"] == 0.9


def test_safe_parse_json_handles_invalid_text():
    parsed = generator._safe_parse_json("plain text summary")
    assert parsed["case_summary"] == "plain text summary"
    assert parsed["key_facts"] is None


def test_generate_summary_returns_structured_output(monkeypatch):
    class DummyResponse:
        def __init__(self, text):
            self.text = text

    class DummyModel:
        def generate_content(self, prompt):
            return DummyResponse('{"case_summary": "Test summary", "key_facts": "Fact A"}')

    monkeypatch.setattr(generator, "_ensure_model", lambda: DummyModel())
    summary = generator.generate_summary("test query", [{"chunk_id": "doc1_p1_c0", "page": 1, "source_document": "doc1", "score": 0.9, "chunk": "Example evidence text."}])

    assert summary["structured"]["case_summary"] == "Test summary"
    assert summary["structured"]["key_facts"] == "Fact A"
    assert isinstance(summary["preferences"], list)


def test_generate_summary_with_no_evidence_returns_fallback(monkeypatch):
    class DummyResponse:
        def __init__(self, text):
            self.text = text

    class DummyModel:
        def generate_content(self, prompt):
            return DummyResponse('{"case_summary": "Test summary", "key_facts": "Fact A"}')

    monkeypatch.setattr(generator, "_ensure_model", lambda: DummyModel())
    summary = generator.generate_summary("test query", [])

    assert summary["structured"]["case_summary"] == "Insufficient evidence found."


def test_save_edit_writes_jsonl_and_returns_data(tmp_path, monkeypatch):
    monkeypatch.setattr(edit_capture, "EDIT_LOG_PATH", str(tmp_path / "edits.jsonl"))
    monkeypatch.setattr(edit_capture, "insert_edit", lambda *args, **kwargs: None)

    data = edit_capture.save_edit("Original text", "Edited text", {"preferences": ["Use clear legal language"]})

    assert data["original"] == "Original text"
    assert data["edited"] == "Edited text"
    assert Path(edit_capture.EDIT_LOG_PATH).exists()

    with open(edit_capture.EDIT_LOG_PATH, "r", encoding="utf-8") as f:
        lines = f.readlines()

    loaded = json.loads(lines[-1])
    assert loaded["edited"] == "Edited text"
    assert loaded["analysis"]["preferences"] == ["Use clear legal language"]


def test_parse_ocr_page_result_supports_v3_and_legacy():
    from app.ocr.extract_text import _parse_ocr_page_result

    v3_lines, v3_scores = _parse_ocr_page_result({
        "rec_texts": ["Line A", "Line B"],
        "rec_scores": [0.95, 0.88],
    })
    assert v3_lines == ["Line A", "Line B"]
    assert v3_scores == [0.95, 0.88]

    legacy_lines, legacy_scores = _parse_ocr_page_result([
        [[[0, 0], [10, 0], [10, 10], [0, 10]], ("Legacy Line", 0.91)]
    ])
    assert legacy_lines == ["Legacy Line"]
    assert legacy_scores == [0.91]


def test_parse_ocr_page_result_groups_table_rows_and_filters_low_conf():
    from app.ocr.extract_text import _parse_ocr_page_result

    lines, scores = _parse_ocr_page_result({
        "rec_texts": ["DIGITAL COMMUNICATION", "304181", "WATERMARKNOISE", "B+"],
        "rec_scores": [0.98, 0.99, 0.25, 0.96],
        "rec_boxes": [
            [120, 10, 320, 30],
            [10, 12, 80, 32],
            [50, 50, 200, 70],
            [400, 11, 430, 31],
        ],
    })
    assert lines == ["304181 | DIGITAL COMMUNICATION | B+"]
    assert scores == [0.98, 0.99, 0.96]


def test_clean_ocr_text_normalizes_and_drops_watermark_noise():
    from app.processing.cleaner import clean_ocr_text

    raw = (
        "SEAT NO. :   T400230715\n"
        "\n"
        "TRIBALPHULEPUNEUNIVERSLEYSAVITRIBALPHULE\n"
        "304181 |  DIGITAL   COMMUNICATION  | B+\n"
    )
    cleaned = clean_ocr_text(raw)
    assert cleaned == (
        "SEAT NO.: T400230715\n"
        "304181 | DIGITAL COMMUNICATION | B+"
    )


def test_safe_parse_json_strips_markdown_fences():
    fenced = '```json\n{"case_summary": "Fenced summary", "key_facts": ["A"]}\n```'
    parsed = generator._safe_parse_json(fenced)
    assert parsed["case_summary"] == "Fenced summary"
    assert parsed["key_facts"] == ["A"]


def test_retrieve_chunks_passes_where_filter_for_source_document(monkeypatch):
    captured = {}

    class DummyCollection:
        def query(self, **kwargs):
            captured.update(kwargs)
            return {"documents": [[]], "metadatas": [[]], "distances": [[]]}

    monkeypatch.setattr(retriever, "generate_embedding", lambda query: [0.0])
    monkeypatch.setattr(retriever, "_get_collection", lambda: DummyCollection())

    retriever.retrieve_chunks("summarize", source_document="photo2.jpeg")
    assert captured["where"] == {"source_document": "photo2.jpeg"}
