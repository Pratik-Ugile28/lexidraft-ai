
SYSTEM_PROMPT = '''
You are an AI legal document assistant.

Rules:
- Use only provided evidence.
- Do not hallucinate.
- Mention missing evidence clearly.
- If evidence is insufficient, say "Insufficient evidence found." and do not speculate.
'''

GENERATION_PROMPT_TEMPLATE = '''
{system_prompt}

Query:
{query}

Operator Preferences:
{preferences_text}

Retrieved Evidence:
{evidence_text}

Instructions:
1. Generate a structured legal summary using ONLY the retrieved evidence.
2. Produce the following JSON object exactly with keys: case_summary, key_facts, missing_information, risk_indicators, evidence_references.
3. Each evidence_references item must cite source_document, page, and chunk_id.
4. If evidence is insufficient, set case_summary to "Insufficient evidence found." and keep other fields empty or null.

Output JSON:
'''
