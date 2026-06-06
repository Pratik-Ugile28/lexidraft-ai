
import streamlit as st
import requests

st.set_page_config(page_title="LexiDraft AI", layout="wide")
st.title("LexiDraft AI")

st.sidebar.header("Actions")
page = st.sidebar.radio("Navigate", ["Upload", "OCR Viewer", "Retrieve", "Generate", "Evaluation", "Edit Review"])

api_base = "http://localhost:8000"

# preserve page results across navigation
for key, default in {
    "upload_result": None,
    "ocr_result": None,
    "retrieve_query": "",
    "retrieval_result": None,
    "generate_query": "",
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

if page == "Upload":
    st.header("Upload Legal Document")
    uploaded = st.file_uploader("Upload legal PDF or image", type=["pdf", "png", "jpg", "jpeg"], key="upload_file")

    if uploaded and st.button("Upload Document"):
        with st.spinner("Uploading and processing document..."):
            response = requests.post(
                f"{api_base}/upload",
                files={"file": uploaded},
            )
            result = response.json()

        if response.status_code == 200:
            st.session_state.upload_result = result
        else:
            st.error("Upload failed")
            if isinstance(result, dict) and result.get("detail"):
                st.write(result.get("detail"))
            else:
                st.write(result)

    if st.session_state.upload_result:
        result = st.session_state.upload_result
        st.success("Document processed successfully")
        st.write("**Filename:**", result.get("filename"))
        st.write("**Overall OCR Confidence:**", result.get("confidence"))
        st.write("**Chunk Count:**", result.get("chunks"))
        st.subheader("OCR Pages")
        for page_info in result.get("pages", []):
            with st.expander(f"Page {page_info.get('page')} - Confidence {page_info.get('confidence')}"):
                st.code(page_info.get("text"), language="text")
    else:
        st.info("No upload result yet. Upload a document to see OCR pages and chunk metadata.")

elif page == "OCR Viewer":
    st.header("OCR Viewer")
    doc_id = st.text_input("Document filename (from upload)", key="ocr_filename")
    if st.button("Show OCR Output"):
        with st.spinner("Loading OCR output..."):
            response = requests.get(f"{api_base}/ocr", params={"filename": doc_id})
            result = response.json()

        if response.status_code == 200:
            st.session_state.ocr_result = result
        else:
            st.error("Unable to load OCR output")
            if isinstance(result, dict) and result.get("detail"):
                st.write(result.get("detail"))
            else:
                st.write(result)

    if st.session_state.ocr_result:
        result = st.session_state.ocr_result
        st.write("**Filename:**", result.get("filename"))
        st.write("**Overall OCR Confidence:**", result.get("confidence"))
        for page_info in result.get("pages", []):
            with st.expander(f"Page {page_info.get('page')} - Confidence {page_info.get('confidence')}"):
                st.code(page_info.get("text"), language="text")
    else:
        st.info("Enter a filename and click Show OCR Output to load stored OCR results.")

elif page == "Retrieve":
    st.header("Retrieve Evidence")
    query = st.text_input("Enter retrieval query", value=st.session_state.retrieve_query, key="retrieve_query")
    if st.button("Retrieve"):
        with st.spinner("Querying retrieval service..."):
            response = requests.get(f"{api_base}/retrieve", params={"query": query})
            result = response.json()

        if response.status_code == 200:
            st.session_state.retrieval_result = result
        else:
            st.error("Retrieval failed")
            if isinstance(result, dict) and result.get("detail"):
                st.write(result.get("detail"))
            else:
                st.write(result)

    if st.session_state.retrieval_result:
        result = st.session_state.retrieval_result
        st.success("Evidence retrieved")
        st.write("**Query:**", result.get("query"))
        for item in result.get("results", []):
            st.markdown(
                f"**Chunk ID:** {item.get('chunk_id')}  \n"
                f"**Page:** {item.get('page')}  \n"
                f"**Score:** {item.get('score')}  \n"
                f"**Source:** {item.get('source_document')}"
            )
            st.code(item.get("chunk"), language="text")
            st.write("---")
    else:
        st.info("No retrieval result yet. Enter a query and click Retrieve to see evidence chunks.")

elif page == "Generate":
    st.header("Generate Grounded Summary")
    query = st.text_input("Enter generation query", value=st.session_state.generate_query, key="generate_query")
    if st.button("Generate Summary"):
        with st.spinner("Generating grounded summary..."):
            response = requests.get(f"{api_base}/generate", params={"query": query})
            result = response.json()

        if response.status_code == 200:
            st.session_state.generation_result = result
        else:
            st.error("Generation failed")
            if isinstance(result, dict) and result.get("detail"):
                st.write(result.get("detail"))
            else:
                st.write(result)

    if st.session_state.generation_result:
        result = st.session_state.generation_result
        summary = result.get("summary", {})
        structured = summary.get("structured") if isinstance(summary, dict) else None

        st.success("Summary generated")
        st.subheader("Case Summary")
        st.write(structured.get("case_summary") if structured else summary)

        st.subheader("Key Facts")
        st.write(structured.get("key_facts") if structured else "N/A")

        st.subheader("Missing Information")
        st.write(structured.get("missing_information") if structured else "N/A")

        st.subheader("Risk Indicators")
        st.write(structured.get("risk_indicators") if structured else "N/A")

        st.subheader("Operator Preferences")
        for pref in summary.get("preferences") or []:
            st.write(f"- {pref}")

        st.subheader("Evidence References")
        for ref in structured.get("evidence_references") or []:
            st.write(ref)

        st.subheader("Raw Model Output")
        st.code(summary.get("raw") if isinstance(summary, dict) else "")
    else:
        st.info("No generation result yet. Enter a query and click Generate Summary to see the output.")

elif page == "Evaluation":
    st.header("Evaluation Metrics")

    st.subheader("OCR Evaluation")
    ocr_confidence = st.number_input("OCR confidence", min_value=0.0, max_value=1.0, value=0.8, step=0.01, key="ocr_confidence")
    if st.button("Evaluate OCR"):
        with st.spinner("Evaluating OCR confidence..."):
            response = requests.get(f"{api_base}/evaluate/ocr", params={"confidence": ocr_confidence})
            result = response.json()

        if response.status_code == 200:
            st.session_state.evaluation_ocr_result = result
        else:
            st.error("OCR evaluation failed")
            if isinstance(result, dict) and result.get("detail"):
                st.write(result.get("detail"))
            else:
                st.write(result)

    if st.session_state.evaluation_ocr_result:
        st.json(st.session_state.evaluation_ocr_result)

    st.subheader("Retrieval Evaluation")
    retrieval_query = st.text_input("Retrieval evaluation query", key="eval_retrieval_query")
    if st.button("Evaluate Retrieval"):
        with st.spinner("Evaluating retrieval..."):
            response = requests.get(f"{api_base}/evaluate/retrieval", params={"query": retrieval_query})
            result = response.json()

        if response.status_code == 200:
            st.session_state.evaluation_retrieval_result = result
        else:
            st.error("Retrieval evaluation failed")
            if isinstance(result, dict) and result.get("detail"):
                st.write(result.get("detail"))
            else:
                st.write(result)

    if st.session_state.evaluation_retrieval_result:
        st.json(st.session_state.evaluation_retrieval_result)

    st.subheader("Grounding Evaluation")
    grounding_query = st.text_input("Grounding evaluation query", key="eval_grounding_query")
    if st.button("Evaluate Grounding"):
        with st.spinner("Evaluating grounding..."):
            response = requests.get(f"{api_base}/evaluate/grounding", params={"query": grounding_query})
            result = response.json()

        if response.status_code == 200:
            st.session_state.evaluation_grounding_result = result
        else:
            st.error("Grounding evaluation failed")
            if isinstance(result, dict) and result.get("detail"):
                st.write(result.get("detail"))
            else:
                st.write(result)

    if st.session_state.evaluation_grounding_result:
        st.json(st.session_state.evaluation_grounding_result)

elif page == "Edit Review":
    st.header("Edit Review")
    original = st.text_area("Original draft", value=st.session_state.original_draft, key="original_draft")
    edited = st.text_area("Edited draft", value=st.session_state.edited_draft, key="edited_draft")
    if st.button("Submit Edit"):
        with st.spinner("Submitting edit for learning..."):
            response = requests.post(
                f"{api_base}/learn",
                json={"original": original, "edited": edited},
            )
            result = response.json()

        if response.status_code == 200:
            st.session_state.edit_review_result = result
        else:
            st.error("Edit submission failed")
            if isinstance(result, dict) and result.get("detail"):
                st.write(result.get("detail"))
            else:
                st.write(result)

    if st.session_state.edit_review_result:
        st.success("Edit submitted")
        st.json(st.session_state.edit_review_result)
