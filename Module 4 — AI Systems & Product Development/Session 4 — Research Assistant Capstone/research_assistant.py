"""
AI Research Assistant — Module 4 Capstone
==========================================
Streamlit app that takes a research topic and produces a structured report
by combining local document search with web retrieval.

Run with:
    streamlit run research_assistant.py

Requires:
    GROQ_API_KEY environment variable set.
"""

import os
import re
import json

import chromadb
import nltk
import requests
import streamlit as st
from bs4 import BeautifulSoup
from groq import Groq
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer

nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

LLM_MODEL = "llama-3.1-8b-instant"

REPORT_SYSTEM_PROMPT = """You are a research assistant. Using ONLY the information in the
provided sources, write a structured research report.

Format your response in Markdown with exactly these three sections:

## Summary
A 3–5 sentence overview of the topic based on the sources.

## Key Findings
A numbered list of the most important facts or insights from the sources.
Include at least 3 findings.

## Sources Used
List each source that contributed to this report.

Rules:
- Do not use any knowledge outside the provided sources.
- If the sources are insufficient to write a meaningful report, say so clearly.
- Be specific — quote or closely paraphrase the source text where helpful.

Sources:
{context}"""

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": (
                "Search the locally indexed document collection for content relevant to a query. "
                "Use this first before fetching web pages."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_webpage",
            "description": (
                "Fetch and read the text content of a web page. "
                "Use this when you need information from a specific URL, "
                "or when local documents don't contain enough information."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Full URL including https://"}
                },
                "required": ["url"],
            },
        },
    },
]


# ---------------------------------------------------------------------------
# Cached resources
# ---------------------------------------------------------------------------

@st.cache_resource
def load_model() -> SentenceTransformer:
    return SentenceTransformer("all-MiniLM-L6-v2")


# ---------------------------------------------------------------------------
# Document helpers
# ---------------------------------------------------------------------------

def chunk_by_sentences(text: str, max_chars: int = 500, overlap: int = 1) -> list[str]:
    sentences = sent_tokenize(text)
    chunks, current, length = [], [], 0
    for s in sentences:
        if length + len(s) > max_chars and current:
            chunks.append(" ".join(current))
            current = current[-overlap:] if overlap else []
            length = sum(len(x) for x in current)
        current.append(s)
        length += len(s)
    if current:
        chunks.append(" ".join(current))
    return [c for c in chunks if len(c.strip()) > 30]


def index_document(collection, text: str, source_name: str, model: SentenceTransformer) -> int:
    chunks = chunk_by_sentences(text)
    if not chunks:
        return 0
    embeddings = model.encode(chunks).tolist()
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", source_name)
    collection.upsert(
        documents=chunks,
        embeddings=embeddings,
        metadatas=[{"source": source_name, "chunk_index": i} for i in range(len(chunks))],
        ids=[f"{safe}_chunk_{i}" for i in range(len(chunks))],
    )
    return len(chunks)


# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------

def search_documents(query: str, collection, model: SentenceTransformer, n: int = 4) -> str:
    if collection.count() == 0:
        return "No documents have been indexed yet."
    emb = model.encode([query]).tolist()
    results = collection.query(
        query_embeddings=emb,
        n_results=min(n, collection.count()),
        include=["documents", "metadatas", "distances"],
    )
    parts = []
    for doc, meta, dist in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        if dist < 0.75:
            parts.append(f"[Source: {meta['source']}]\n{doc}")
    return "\n\n---\n\n".join(parts) if parts else "No sufficiently relevant chunks found."


def fetch_webpage(url: str) -> str:
    try:
        headers = {"User-Agent": "Mozilla/5.0 (research-assistant)"}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
        text = re.sub(r"\s+", " ", soup.get_text(separator=" ")).strip()
        return f"[Source: {url}]\n{text[:4000]}"
    except Exception as e:
        return f"Error fetching {url}: {e}"


# ---------------------------------------------------------------------------
# Research report generation
# ---------------------------------------------------------------------------

def research_report(
    topic: str,
    collection,
    model: SentenceTransformer,
    groq_client: Groq,
    max_iterations: int = 6,
) -> tuple[str, list[str]]:
    """
    Run an agent loop to gather information on the topic, then synthesise
    a structured Markdown report.

    Returns (report_markdown, list_of_sources_consulted).
    """
    gathered_sources: list[str] = []
    gathered_context: list[str] = []

    def dispatch(name: str, args: dict) -> str:
        if name == "search_documents":
            result = search_documents(args["query"], collection, model)
        elif name == "fetch_webpage":
            result = fetch_webpage(args["url"])
        else:
            result = f"Unknown tool: {name}"
        # Track sources
        if "[Source:" in result:
            for line in result.splitlines():
                if line.startswith("[Source:"):
                    src = line.strip("[Source:]").strip()
                    if src not in gathered_sources:
                        gathered_sources.append(src)
        gathered_context.append(result)
        return result

    # --- Phase 1: Gather information via agent loop ---
    gather_prompt = (
        f"Research the following topic thoroughly: '{topic}'\n\n"
        "Use the search_documents tool to check local documents first. "
        "Then use fetch_webpage if you need additional information from the web. "
        "Gather at least 2 distinct pieces of information before stopping. "
        "When you have gathered enough, respond with: RESEARCH_COMPLETE"
    )

    messages = [
        {"role": "system", "content": "You are a research assistant. Gather information using your tools before answering."},
        {"role": "user", "content": gather_prompt},
    ]

    for _ in range(max_iterations):
        response = groq_client.chat.completions.create(
            model=LLM_MODEL,
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto",
            temperature=0.1,
        )
        choice = response.choices[0]

        if choice.finish_reason == "stop":
            break  # Agent is done gathering

        if choice.finish_reason == "tool_calls":
            messages.append(choice.message)
            for tc in choice.message.tool_calls:
                args = json.loads(tc.function.arguments)
                result = dispatch(tc.function.name, args)
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                })

    # --- Phase 2: Synthesise the report ---
    if not gathered_context:
        return "The research assistant could not find sufficient information on this topic.", []

    full_context = "\n\n========\n\n".join(gathered_context)

    report_response = groq_client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": REPORT_SYSTEM_PROMPT.format(context=full_context[:6000])},
            {"role": "user", "content": f"Write the research report on: {topic}"},
        ],
        temperature=0.2,
    )
    return report_response.choices[0].message.content, gathered_sources


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------

def init_state():
    if "collection" not in st.session_state:
        db = chromadb.Client()
        st.session_state.collection = db.get_or_create_collection(
            "research_docs", metadata={"hnsw:space": "cosine"}
        )
    if "indexed_sources" not in st.session_state:
        st.session_state.indexed_sources = []
    if "reports" not in st.session_state:
        st.session_state.reports = []  # list of {topic, report, sources}


# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------

def render_sidebar(model: SentenceTransformer):
    with st.sidebar:
        st.header("📂 Index Documents")
        st.caption("Optional — the assistant can also research from the web without local docs.")

        uploaded = st.file_uploader("Upload .txt or .md files", type=["txt", "md"], accept_multiple_files=True)
        url_input = st.text_input("Or enter a URL to index")

        if st.button("Index", use_container_width=True):
            sources = []
            for f in uploaded:
                text = f.read().decode("utf-8", errors="replace")
                sources.append((text, f.name))
            if url_input.strip():
                with st.spinner("Fetching URL..."):
                    try:
                        r = requests.get(url_input.strip(), headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
                        soup = BeautifulSoup(r.text, "html.parser")
                        for tag in soup(["script", "style", "nav", "footer"]):
                            tag.decompose()
                        text = re.sub(r"\s+", " ", soup.get_text(" ")).strip()
                        sources.append((text, url_input.strip()))
                    except Exception as e:
                        st.error(f"URL fetch failed: {e}")

            if sources:
                with st.spinner("Indexing..."):
                    for text, name in sources:
                        n = index_document(st.session_state.collection, text, name, model)
                        if name not in st.session_state.indexed_sources:
                            st.session_state.indexed_sources.append(name)
                        st.success(f"✓ {name} — {n} chunks")
            elif not url_input.strip():
                st.info("No files or URL provided.")

        if st.session_state.indexed_sources:
            st.divider()
            st.subheader("Indexed Sources")
            for src in st.session_state.indexed_sources:
                st.caption(f"• {src}")
            st.caption(f"Total chunks: {st.session_state.collection.count()}")


def main():
    st.set_page_config(page_title="AI Research Assistant", page_icon="🔬", layout="wide")

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        st.error("**GROQ_API_KEY not found.** Set it before launching: `export GROQ_API_KEY='gsk_...'`")
        st.stop()

    groq_client = Groq(api_key=api_key)
    model = load_model()
    init_state()

    render_sidebar(model)

    st.title("🔬 AI Research Assistant")
    st.caption(
        "Enter a research topic. The assistant will search your indexed documents "
        "and the web, then produce a structured report."
    )

    st.divider()

    topic = st.text_input("Research topic", placeholder="e.g. How does RAG reduce hallucinations in LLMs?")

    col1, col2 = st.columns([1, 5])
    with col1:
        run = st.button("Generate Report", use_container_width=True, type="primary")
    with col2:
        if st.session_state.reports and st.button("Clear reports"):
            st.session_state.reports = []
            st.rerun()

    if run and topic.strip():
        with st.spinner("Researching… this may take 15–30 seconds."):
            report, sources = research_report(
                topic.strip(),
                st.session_state.collection,
                model,
                groq_client,
            )
        st.session_state.reports.insert(0, {
            "topic": topic.strip(),
            "report": report,
            "sources": sources,
        })

    # Display reports (most recent first)
    for entry in st.session_state.reports:
        st.subheader(f"📋 {entry['topic']}")
        st.markdown(entry["report"])
        if entry["sources"]:
            with st.expander("Sources consulted by the agent"):
                for src in entry["sources"]:
                    st.caption(f"• {src}")
        st.divider()

    if not st.session_state.reports:
        st.info("Enter a topic above and click **Generate Report** to get started.")


if __name__ == "__main__":
    main()
