
import json
import os
from dotenv import load_dotenv
from app.generation.prompts import SYSTEM_PROMPT, GENERATION_PROMPT_TEMPLATE
from app.learning.adaptive_prompting import build_preferences
from app.utils.logger import get_logger

logger = get_logger(__name__)

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
model = None

def _ensure_model():
    global model
    if model is not None:
        return model

    api_key = os.getenv("GEMINI_API_KEY") or gemini_api_key
    if not api_key:
        logger.error("GEMINI_API_KEY is missing from environment")
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="Missing GEMINI_API_KEY in environment. Please set it in .env or env vars.")

    import google.generativeai as genai
    genai.configure(api_key=api_key)
    model_name = os.getenv("GEMINI_MODEL") or gemini_model
    logger.info("Using Gemini model: %s", model_name)
    model = genai.GenerativeModel(model_name)
    return model


def _format_evidence(evidence_chunks):
    lines = []
    for entry in evidence_chunks:
        if not entry:
            continue
        lines.append(
            f"- Chunk ID: {entry.get('chunk_id')} | Page: {entry.get('page')} | Source: {entry.get('source_document')} | Score: {entry.get('score')}\n  Text: {entry.get('chunk')}"
        )
    return "\n\n".join(lines)


def _format_preferences(preferences):
    if not preferences:
        return "None"
    return "\n".join(f"- {pref}" for pref in preferences)


def _safe_parse_json(text):
    cleaned = (text or "").strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            try:
                return json.loads(cleaned[start:end + 1])
            except Exception:
                pass
    return {
        "case_summary": text,
        "key_facts": None,
        "missing_information": None,
        "risk_indicators": None,
        "evidence_references": None
    }


def generate_summary(query, evidence_chunks):
    evidence_text = _format_evidence(evidence_chunks)
    preferences = build_preferences()
    preferences_text = _format_preferences(preferences)

    prompt = GENERATION_PROMPT_TEMPLATE.format(
        system_prompt=SYSTEM_PROMPT,
        query=query,
        preferences_text=preferences_text,
        evidence_text=evidence_text
    )

    try:
        logger.info("Calling Gemini for query: %s", query)
        response = _ensure_model().generate_content(prompt)
        raw_text = response.text.strip()
        parsed = _safe_parse_json(raw_text)
    except Exception as exc:
        logger.exception("Gemini generation failed")
        from fastapi import HTTPException
        raise HTTPException(status_code=502, detail=f"LLM generation failed: {str(exc)}")

    if not evidence_chunks:
        parsed = {
            "case_summary": "Insufficient evidence found.",
            "key_facts": None,
            "missing_information": None,
            "risk_indicators": None,
            "evidence_references": None
        }

    return {
        "raw": raw_text,
        "structured": parsed,
        "preferences": preferences
    }
