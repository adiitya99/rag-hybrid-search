
import requests
import streamlit as st
from urllib.parse import quote

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="NEXUS | Document Intelligence",
    page_icon="?",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- DESIGN SYSTEM ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

:root {
    --bg: #0b0d12;
    --panel: #11141c;
    --panel2: #171b25;
    --border: rgba(255,255,255,0.08);
    --muted: #9299aa;
    --text: #edf0f7;
    --accent: #9b8cff;
    --accent2: #6e8cff;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 80% 0%, rgba(110,140,255,.09), transparent 35%),
        var(--bg);
    color: var(--text);
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #0e1118;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -0.6px;
}

.brand {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 25px;
    font-weight: 700;
    letter-spacing: -1px;
    color: #f5f4ff;
}

.brand span {
    color: var(--accent);
}

.eyebrow {
    color: var(--accent);
    text-transform: uppercase;
    letter-spacing: 2px;
    font-size: 10px;
    font-weight: 700;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(30px, 4vw, 43px);
    font-weight: 700;
    letter-spacing: -1.8px;
    line-height: 1.15;
    margin: 8px 0;
    color: #f5f6fc;
}

.hero-subtitle {
    color: #9299aa;
    font-size: 14px;
    margin-bottom: 22px;
}

.metric-card {
    background: linear-gradient(145deg, #171b26, #11141c);
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 17px 19px;
    min-height: 100px;
}

.metric-label {
    color: #9299aa;
    font-size: 12px;
    font-weight: 500;
}

.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 27px;
    font-weight: 700;
    margin-top: 7px;
    color: #f4f4fa;
}

.section-label {
    color: #9299aa;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin: 20px 0 10px;
}

.source-card {
    background: #151925;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
    margin: 8px 0;
    font-size: 13px;
}

.source-name {
    color: #c9c0ff;
    font-weight: 600;
    margin-bottom: 5px;
}

.source-meta {
    color: #858da0;
    font-size: 11px;
}

.welcome-card {
    background: linear-gradient(135deg, rgba(155,140,255,.10), rgba(110,140,255,.04));
    border: 1px solid rgba(155,140,255,.18);
    border-radius: 18px;
    padding: 25px;
    margin: 20px 0;
}

.welcome-card h3 {
    margin-top: 0;
    color: #eeeaff;
}

.welcome-card p {
    color: #a4a9b8;
    font-size: 13px;
    line-height: 1.7;
}

.stButton > button {
    border-radius: 9px;
    border: 1px solid var(--border);
    font-weight: 600;
    transition: all .2s ease;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(110deg, #8875ed, #637fe9);
    color: white;
    border: none;
}

.stButton > button:hover {
    border-color: var(--accent);
    color: white;
}

.stChatMessage {
    background: #131722;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 12px;
}

[data-testid="stChatInput"] {
    border-color: rgba(155,140,255,.35);
}

[data-testid="stExpander"] {
    border: 1px solid var(--border);
    border-radius: 10px;
    background: rgba(255,255,255,.015);
}

.stCaption, small {
    color: #9299aa !important;
}

hr {
    border-color: var(--border);
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ---------------- API HELPERS ----------------

def api_request(method, endpoint, **kwargs):
    try:
        response = requests.request(
            method,
            f"{API_URL}{endpoint}",
            timeout=180,
            **kwargs
        )
        response.raise_for_status()
        return response.json(), None

    except requests.exceptions.ConnectionError:
        return None, "Cannot connect to FastAPI. Check whether the backend is running."

    except requests.exceptions.HTTPError as error:
        try:
            message = error.response.json().get("detail", str(error))
        except Exception:
            message = str(error)
        return None, message

    except requests.exceptions.RequestException as error:
        return None, str(error)


def render_sources(sources):
    if not sources:
        return

    with st.expander(f"?? Sources ? {len(sources)}"):
        for source in sources:
            st.markdown(
                f'<div class="source-card">'
                f'<div class="source-name">?? {source}</div>'
                f'<div class="source-meta">Retrieved document</div>'
                f'</div>',
                unsafe_allow_html=True
            )


def render_context(results):
    if not results:
        return

    with st.expander(f"?? Retrieved context ? {len(results)} chunks"):
        for index, item in enumerate(results, 1):
            metadata = item.get("metadata") or {}
            source = metadata.get("source", "Unknown source")

            st.markdown(f"**{index}. {source}**")
            st.write(item.get("text", ""))

            score = item.get("rrf_score")
            if score is not None:
                st.caption(f"RRF score: {score:.5f}")

            st.divider()


# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "top_k" not in st.session_state:
    st.session_state.top_k = 5


# ---------------- FETCH BACKEND DATA ----------------

health, health_error = api_request("GET", "/health")
document_data, document_error = api_request("GET", "/documents")

documents = (
    document_data.get("documents", [])
    if document_data else []
)

document_names = [
    document.get("filename")
    for document in documents
    if document.get("filename")
]


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown(
        '<div class="brand">NEX<span>US</span> ?</div>',
        unsafe_allow_html=True
    )

    st.caption("DOCUMENT INTELLIGENCE PLATFORM")
    st.divider()

    st.markdown('<div class="section-label">SYSTEM STATUS</div>',
                unsafe_allow_html=True)

    if health:
        if health.get("status") == "healthy":
            st.success("? All systems operational")
        else:
            st.warning("? Backend partially available")

        components = health.get("components", {})

        for name, status in components.items():
            symbol = "??" if status == "healthy" else "??"
            st.caption(f"{symbol} {name.replace('_', ' ').title()}")

        st.metric(
            "Indexed chunks",
            health.get("indexed_chunks", 0)
        )
    else:
        st.error(health_error or "Backend unavailable")

    st.divider()

    st.markdown('<div class="section-label">KNOWLEDGE BASE</div>',
                unsafe_allow_html=True)

    selected_source = st.selectbox(
        "Search within",
        options=["All documents"] + document_names,
        help="Choose a document to restrict the search."
    )

    if document_error:
        st.error(document_error)

    st.divider()

    st.markdown('<div class="section-label">UPLOAD DOCUMENT</div>',
                unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Add to knowledge base",
        type=["pdf", "docx", "txt"],
        help="Maximum file size: 20 MB"
    )

    if st.button(
        "?  Upload and index",
        type="primary",
        use_container_width=True
    ):
        if uploaded_file is None:
            st.warning("Select a document first.")
        else:
            with st.spinner("Extracting, chunking and indexing..."):
                result, error = api_request(
                    "POST",
                    "/documents/upload",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type or "application/octet-stream"
                        )
                    }
                )

            if error:
                st.error(error)
            else:
                st.success(result.get("message", "Document indexed."))
                st.rerun()

    st.divider()

    st.markdown('<div class="section-label">YOUR DOCUMENTS</div>',
                unsafe_allow_html=True)

    if documents:
        st.caption(
            f"{len(documents)} documents ? "
            f"{document_data.get('total_chunks', 0)} chunks"
        )

        for document in documents:
            filename = document["filename"]

            with st.expander(f"?? {filename}"):
                st.caption(
                    f"{document.get('file_type', 'Document')} ? "
                    f"{document.get('chunks', 0)} chunks"
                )

                if st.button(
                    "Delete document",
                    key=f"delete_{filename}",
                    use_container_width=True
                ):
                    result, error = api_request(
                        "DELETE",
                        f"/documents/{quote(filename, safe='')}"
                    )

                    if error:
                        st.error(error)
                    else:
                        st.success("Document deleted.")
                        st.rerun()
    else:
        st.info("No documents indexed yet.")

    st.divider()

    with st.expander("?? Search settings"):
        st.session_state.top_k = st.slider(
            "Retrieved chunks",
            min_value=1,
            max_value=10,
            value=st.session_state.top_k
        )

        show_context = st.checkbox(
            "Show retrieved context",
            value=True
        )

    st.caption("NEXUS ? Local RAG Engine")


# ---------------- MAIN WORKSPACE ----------------

st.markdown(
    '<div class="eyebrow">? INTELLIGENT DOCUMENT SEARCH</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-title">Your documents.<br>'
    '<span style="color:#a99aff">One intelligent workspace.</span></div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-subtitle">'
    'Ask questions, explore information and get grounded answers '
    'from your documents.'
    '</div>',
    unsafe_allow_html=True
)


# ---------------- METRIC CARDS ----------------

total_docs = len(documents)
total_chunks = document_data.get("total_chunks", 0) if document_data else 0

status_text = (
    "Online"
    if health and health.get("status") == "healthy"
    else "Offline"
)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">KNOWLEDGE BASE</div>'
        f'<div class="metric-value">{total_docs}</div>'
        f'<div class="source-meta">Indexed documents</div>'
        f'</div>',
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">TOTAL KNOWLEDGE</div>'
        f'<div class="metric-value">{total_chunks}</div>'
        f'<div class="source-meta">Searchable chunks</div>'
        f'</div>',
        unsafe_allow_html=True
    )

with col3:
    status_color = "#6fe0ad" if status_text == "Online" else "#ff8585"
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">ENGINE STATUS</div>'
        f'<div class="metric-value" style="color:{status_color}">'
        f'{status_text}</div>'
        f'<div class="source-meta">FastAPI connection</div>'
        f'</div>',
        unsafe_allow_html=True
    )


# ---------------- CHAT WORKSPACE ----------------

st.markdown('<div class="section-label">AI ASSISTANT</div>',
            unsafe_allow_html=True)

filter_label = (
    "All indexed documents"
    if selected_source == "All documents"
    else selected_source
)

st.caption(f"Searching in: {filter_label}")

if not st.session_state.messages:
    st.markdown("""
    <div class="welcome-card">
        <div class="eyebrow">WELCOME TO NEXUS</div>
        <h3>What would you like to know?</h3>
        <p>
        Ask questions about your uploaded policies, reports and documents.
        Answers are generated using retrieved document context, with
        source references to help you verify the information.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**Try asking**")

    suggestions = [
        "How many annual leave days do employees receive?",
        "What is the password policy?",
        "How frequently is company data backed up?"
    ]

    suggestion_cols = st.columns(3)

    for index, suggestion in enumerate(suggestions):
        with suggestion_cols[index]:
            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                use_container_width=True
            ):
                st.session_state.pending_question = suggestion
                st.rerun()


# ---------------- CHAT HISTORY ----------------

show_context = locals().get("show_context", True)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant":
            render_sources(message.get("sources", []))

            if show_context:
                render_context(message.get("results", []))


# ---------------- QUESTION INPUT ----------------

question = st.chat_input(
    "Ask anything about your documents..."
)

pending_question = st.session_state.pop("pending_question", None)

if pending_question:
    question = pending_question

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Searching knowledge base and generating answer..."):

            payload = {
                "query": question,
                "top_k": st.session_state.top_k
            }

            if selected_source != "All documents":
                payload["source"] = selected_source

            result, error = api_request(
                "POST",
                "/search",
                json=payload
            )

        if error:
            st.error(error)

            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Request failed: {error}",
                "sources": [],
                "results": []
            })

        else:
            answer = result.get(
                "answer",
                "No answer returned by the assistant."
            )

            sources = result.get("sources", [])
            results = result.get("results", [])

            st.markdown(answer)
            render_sources(sources)

            if show_context:
                render_context(results)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "results": results
            })


# ---------------- FOOTER ----------------

st.divider()

footer_left, footer_right = st.columns([3, 1])

with footer_left:
    st.caption("NEXUS ? Hybrid Retrieval-Augmented Generation")

with footer_right:
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
