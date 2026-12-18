import os
import requests
import streamlit as st

st.set_page_config(page_title="LexiDraft AI", layout="wide")

API_BASE = os.getenv("LEXIDRAFT_API_BASE", "http://localhost:8000")


def _api_request(method: str, path: str, **kwargs):
    """Call the FastAPI backend and return (ok, data_or_error_message)."""
    try:
        response = requests.request(method, f"{API_BASE}{path}", timeout=120, **kwargs)
    except requests.RequestException as exc:
        return False, f"Cannot reach backend at {API_BASE}: {exc}"

    try:
        payload = response.json()
    except ValueError:
        payload = response.text

    if response.status_code == 200:
        return True, payload

    detail = payload.get("detail") if isinstance(payload, dict) else payload
    return False, detail or f"Request failed with status {response.status_code}"


def _render_ocr_pages(pages):
    for page_info in pages or []:
        page_num = page_info.get("page")
        conf = page_info.get("confidence")
        with st.expander(f"Page {page_num} (Confidence: {conf})", expanded=(len(pages) == 1)):
            st.text_area(
                f"Extracted text - Page {page_num}",
                value=page_info.get("text") or "",
                height=260,
                label_visibility="collapsed",
                key=f"ocr_page_view_{page_num}_{hash(page_info.get('text') or '')}",
            )


# Preserve state across interactions
for key, default in {
    "upload_result": None,
    "ocr_result": None,
    "retrieval_result": None,
    "generation_result": None,
    "evaluation_ocr_result": None,
    "evaluation_retrieval_result": None,
    "evaluation_grounding_result": None,
    "original_draft": "",
    "edited_draft": "",
    "edit_review_result": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

st.title("LexiDraft AI")
st.caption("1. Upload a document  →  2. Ask a question or generate a summary  →  3. Refine & teach your style")

tab_upload, tab_ask, tab_review, tab_eval = st.tabs(
    ["1. Upload Document", "2. Ask & Summarize", "3. Review & Teach", "Advanced: Evaluation"]
)

# ---------------------------------------------------------------------------
# Tab 1: Upload & Inspect
# ---------------------------------------------------------------------------
with tab_upload:
    st.subheader("Upload a PDF or Image")
    st.write("Upload a document to extract its text and index it for search and summarization.")

    uploaded = st.file_uploader(
        "Choose a PDF, PNG, or JPG file",
        type=["pdf", "png", "jpg", "jpeg"],
        key="upload_file",
    )

    if uploaded and st.button("Process Document", type="primary"):
        with st.spinner("Extracting text and indexing document..."):
            ok, result = _api_request("POST", "/upload", files={"file": uploaded})
        if ok:
            st.session_state.upload_result = result
            st.session_state.ocr_result = result
        else:
            st.error(f"Upload failed: {result}")

    if st.session_state.upload_result:
        res = st.session_state.upload_result
        st.success(f"Processed **{res.get('filename')}** — you can now switch to **2. Ask & Summarize**.")
        c1, c2, c3 = st.columns(3)
        c1.metric("Filename", res.get("filename") or "-")
        c2.metric("OCR Confidence", res.get("confidence") if res.get("confidence") is not None else "-")
        c3.metric("Indexed Chunks", res.get("chunks") if res.get("chunks") is not None else "-")
        _render_ocr_pages(res.get("pages"))

    with st.expander("Look up a previously uploaded document"):
        doc_id = st.text_input("Document filename (e.g. marksheet.jpeg)", key="ocr_filename")
        if st.button("Load Stored OCR"):
            with st.spinner("Loading OCR output..."):
                ok, result = _api_request("GET", "/ocr", params={"filename": doc_id})
            if ok:
                st.session_state.ocr_result = result
            else:
                st.error(f"Unable to load OCR output: {result}")

        if st.session_state.ocr_result and st.session_state.ocr_result is not st.session_state.upload_result:
            res = st.session_state.ocr_result
            st.write(f"**Filename:** {res.get('filename')}  |  **Confidence:** {res.get('confidence')}")
            _render_ocr_pages(res.get("pages"))

# ---------------------------------------------------------------------------
# Tab 2: Ask & Summarize
# ---------------------------------------------------------------------------
with tab_ask:
    st.subheader("Ask a Question or Summarize")
    st.write("Search your uploaded documents and generate a structured, evidence-backed summary.")

    query = st.text_input(
        "What would you like to know or summarize?",
        placeholder="e.g., Summarize the key facts, grades, obligations, or risks",
        key="ask_query",
    )
    default_doc = ""
    if isinstance(st.session_state.upload_result, dict):
        default_doc = st.session_state.upload_result.get("filename") or ""
    source_doc = st.text_input(
        "Filter by document filename (optional — leave blank to search all uploaded documents)",
        value=default_doc,
        placeholder="e.g., photo2.jpeg",
        key="ask_source_doc",
    )

    col_gen, col_ret = st.columns([1, 1])
    with col_gen:
        run_generate = st.button("Generate Summary", type="primary", use_container_width=True)
    with col_ret:
        run_retrieve = st.button("Search Evidence Only", use_container_width=True)

    params = {"query": query}
    if source_doc.strip():
        params["source_document"] = source_doc.strip()

    if run_generate:
        if not query.strip():
            st.warning("Please enter a question or summary prompt first.")
        else:
            with st.spinner("Retrieving evidence and generating summary..."):
                ok, result = _api_request("GET", "/generate", params=params)
            if ok:
                st.session_state.generation_result = result
                st.session_state.retrieval_result = {
                    "query": query,
                    "results": result.get("evidence", []),
                }
            else:
                st.error(f"Generation failed: {result}")

    if run_retrieve:
        if not query.strip():
            st.warning("Please enter a search query first.")
        else:
            with st.spinner("Searching indexed chunks..."):
                ok, result = _api_request("GET", "/retrieve", params=params)
            if ok:
                st.session_state.retrieval_result = result
            else:
                st.error(f"Retrieval failed: {result}")

    if st.session_state.generation_result:
        res = st.session_state.generation_result
        summary = res.get("summary", {}) if isinstance(res, dict) else {}
        structured = summary.get("structured") if isinstance(summary, dict) else None

        st.markdown("### Summary")
        case_summary = structured.get("case_summary") if isinstance(structured, dict) else summary
        st.write(case_summary or "No summary returned.")

        if isinstance(structured, dict):
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Key Facts**")
                st.write(structured.get("key_facts") or "None")
                st.markdown("**Missing Information**")
                st.write(structured.get("missing_information") or "None")
            with col_b:
                st.markdown("**Risk Indicators**")
                st.write(structured.get("risk_indicators") or "None")
                st.markdown("**Evidence References**")
                refs = structured.get("evidence_references") or []
                if isinstance(refs, list) and refs:
                    for ref in refs:
                        st.write(f"- {ref}")
                else:
                    st.write(refs or "None")

        if case_summary and st.button("Send Summary to Review & Teach"):
            st.session_state.original_draft = str(case_summary)
            st.session_state.edited_draft = str(case_summary)
            st.info("Copied to **3. Review & Teach**.")

        with st.expander("Technical Details (Preferences & Raw Output)"):
            st.markdown("**Applied Operator Preferences**")
            prefs = summary.get("preferences") or []
            if prefs:
                for pref in prefs:
                    st.write(f"- {pref}")
            else:
                st.write("None yet.")
            st.markdown("**Raw Model Output**")
            st.code(summary.get("raw") or "", language="json")

    if st.session_state.retrieval_result:
        ret = st.session_state.retrieval_result
        results = ret.get("results") or []
        with st.expander(f"Supporting Evidence Chunks ({len(results)})", expanded=not bool(st.session_state.generation_result)):
            if not results:
                st.info("No matching chunks found. Make sure you uploaded a document first.")
            for item in results:
                st.markdown(
                    f"**{item.get('source_document')}** · Page {item.get('page')} · "
                    f"Score `{item.get('score')}` · `{item.get('chunk_id')}`"
                )
                st.code(item.get("chunk") or "", language="text")

# ---------------------------------------------------------------------------
# Tab 3: Review & Teach
# ---------------------------------------------------------------------------
with tab_review:
    st.subheader("Refine a Draft & Teach Your Preferences")
    st.write("Edit a generated summary so LexiDraft learns your preferred tone, phrasing, and formatting.")

    original = st.text_area("Original draft", height=160, key="original_draft")
    edited = st.text_area("Your edited version", height=160, key="edited_draft")

    if st.button("Save Edit & Learn", type="primary"):
        if not original.strip() or not edited.strip():
            st.warning("Both original and edited drafts are required.")
        else:
            with st.spinner("Analyzing edit and saving preferences..."):
                ok, result = _api_request("POST", "/learn", json={"original": original, "edited": edited})
            if ok:
                st.session_state.edit_review_result = result
            else:
                st.error(f"Edit submission failed: {result}")

    if st.session_state.edit_review_result:
        st.success("Preferences learned and saved for future summaries.")
        st.json(st.session_state.edit_review_result)

# ---------------------------------------------------------------------------
# Tab 4: Advanced Evaluation
# ---------------------------------------------------------------------------
with tab_eval:
    st.subheader("Quality Evaluation")
    st.write("Diagnostic checks for OCR confidence, retrieval relevance, and summary grounding.")

    with st.expander("OCR Quality Check"):
        ocr_conf = st.number_input("OCR confidence", min_value=0.0, max_value=1.0, value=0.8, step=0.01, key="ocr_confidence")
        if st.button("Evaluate OCR"):
            ok, result = _api_request("GET", "/evaluate/ocr", params={"confidence": ocr_conf})
            if ok:
                st.session_state.evaluation_ocr_result = result
            else:
                st.error(f"OCR evaluation failed: {result}")
        if st.session_state.evaluation_ocr_result:
            st.json(st.session_state.evaluation_ocr_result)

    with st.expander("Retrieval Quality Check"):
        ret_q = st.text_input("Retrieval evaluation query", key="eval_retrieval_query")
        if st.button("Evaluate Retrieval"):
            ok, result = _api_request("GET", "/evaluate/retrieval", params={"query": ret_q})
            if ok:
                st.session_state.evaluation_retrieval_result = result
            else:
                st.error(f"Retrieval evaluation failed: {result}")
        if st.session_state.evaluation_retrieval_result:
            st.json(st.session_state.evaluation_retrieval_result)

    with st.expander("Grounding Quality Check"):
        gnd_q = st.text_input("Grounding evaluation query", key="eval_grounding_query")
        if st.button("Evaluate Grounding"):
            with st.spinner("Evaluating grounding..."):
                ok, result = _api_request("GET", "/evaluate/grounding", params={"query": gnd_q})
            if ok:
                st.session_state.evaluation_grounding_result = result
            else:
                st.error(f"Grounding evaluation failed: {result}")
        if st.session_state.evaluation_grounding_result:
            st.json(st.session_state.evaluation_grounding_result)
