"""
RAG Document Q&A — Streamlit App
Module 4 · Session 4

Run with:
    streamlit run app.py

Requires:
    pip install streamlit sentence-transformers chromadb groq requests beautifulsoup4 nltk
    export GROQ_API_KEY="gsk_..."
"""

import os
import re
import tempfile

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

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
LLM_MODEL = "llama-3.1-8b-instant"
DEFAULT_N_CHUNKS = 4
DEFAULT_THRESHOLD = 0.7

SYSTEM_PROMPT_TEMPLATE = """You are a helpful assistant that answers questions based strictly on the provided context.

Rules:
- Answer using ONLY the information in the context below.
- If the context does not contain enough information to answer, say: "I don't have enough information in my documents to answer that."
- Do not use your general knowledge to fill in gaps.
- Be concise and clear.

Context:
{context}"""


# ---------------------------------------------------------------------------
# Cached resource: embedding model (loaded once for the app lifetime)
# ---------------------------------------------------------------------------

@st.cache_resource
def load_embedding_model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


# ---------------------------------------------------------------------------
# Document loading
# ---------------------------------------------------------------------------

def load_text_file(file_bytes: bytes) -> str:
    return file_bytes.decode("utf-8", errors="replace")


def load_url(url: str, timeout: int = 10) -> str:
    headers = {"User-Agent": "Mozilla/5.0 (rag-bootcamp-app)"}
    response = requests.get(url, headers=headers, timeout=timeout)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
        tag.decompose()
    text = soup.get_text(separator=" ")
    return re.sub(r"\s+", " ", text).strip()


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------

def chunk_by_sentences(text: str, max_chars: int = 500, overlap_sentences: int = 1) -> list[str]:
    sentences = sent_tokenize(text)
    chunks, current, length = [], [], 0
    for sentence in sentences:
        if length + len(sentence) > max_chars and current:
            chunks.append(" ".join(current))
            current = current[-overlap_sentences:] if overlap_sentences else []
            length = sum(len(s) for s in current)
        current.append(sentence)
        length += len(sentence)
    if current:
        chunks.append(" ".join(current))
    return [c for c in chunks if len(c.strip()) > 30]


# ---------------------------------------------------------------------------
# Indexing
# ---------------------------------------------------------------------------

def index_document(collection, text: str, source_name: str, model: SentenceTransformer) -> int:
    chunks = chunk_by_sentences(text)
    if not chunks:
        return 0
    embeddings = model.encode(chunks).tolist()
    safe_source = re.sub(r"[^a-zA-Z0-9_-]", "_", source_name)
    collection.upsert(
        documents=chunks,
        embeddings=embeddings,
        metadatas=[{"source": source_name, "chunk_index": i} for i, _ in enumerate(chunks)],
        ids=[f"{safe_source}_chunk_{i}" for i in range(len(chunks))],
    )
    return len(chunks)


# ---------------------------------------------------------------------------
# Retrieval
# ---------------------------------------------------------------------------

def retrieve_chunks(collection, query: str, model: SentenceTransformer, n_results: int) -> list[dict]:
    query_embedding = model.encode([query]).tolist()
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(n_results, collection.count()),
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"text": doc, "source": meta["source"], "distance": round(dist, 4)}
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        )
    ]


# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------

def generate_answer(
    question: str,
    chunks: list[dict],
    groq_client: Groq,
) -> str:
    context_parts = [f"[Source: {c['source']}]\n{c['text']}" for c in chunks]
    context_str = "\n\n---\n\n".join(context_parts)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT_TEMPLATE.format(context=context_str)},
        {"role": "user",   "content": question},
    ]
    response = groq_client.chat.completions.create(
        model=LLM_MODEL,
        messages=messages,
        temperature=0.2,
    )
    return response.choices[0].message.content


# ---------------------------------------------------------------------------
# Full RAG query
# ---------------------------------------------------------------------------

def rag_query(
    question: str,
    collection,
    model: SentenceTransformer,
    groq_client: Groq,
    n_chunks: int,
    threshold: float,
) -> tuple[str, list[dict]]:
    if collection.count() == 0:
        return "No documents have been indexed yet. Upload a document in the sidebar first.", []

    chunks = retrieve_chunks(collection, question, model, n_results=n_chunks)
    relevant = [c for c in chunks if c["distance"] < threshold]

    if not relevant:
        return "I don't have enough information in my documents to answer that.", []

    answer = generate_answer(question, relevant, groq_client)
    return answer, relevant


# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------

def init_session_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "collection" not in st.session_state:
        # In-memory ChromaDB client — data lives for this browser session
        db_client = chromadb.Client()
        st.session_state.collection = db_client.get_or_create_collection(
            name="session_docs",
            metadata={"hnsw:space": "cosine"},
        )

    if "indexed_sources" not in st.session_state:
        st.session_state.indexed_sources = []


# ---------------------------------------------------------------------------
# UI — Sidebar
# ---------------------------------------------------------------------------

def render_sidebar(model: SentenceTransformer) -> tuple[int, float]:
    with st.sidebar:
        st.header("📂 Index Documents")

        # File upload
        uploaded_files = st.file_uploader(
            "Upload .txt or .md files",
            type=["txt", "md"],
            accept_multiple_files=True,
        )

        # URL input
        url_input = st.text_input("Or enter a URL to index")

        if st.button("Index", use_container_width=True):
            sources_to_index = []

            for f in uploaded_files:
                text = load_text_file(f.read())
                sources_to_index.append((text, f.name))

            if url_input.strip():
                with st.spinner("Fetching URL..."):
                    try:
                        text = load_url(url_input.strip())
                        sources_to_index.append((text, url_input.strip()))
                    except Exception as e:
                        st.error(f"Failed to fetch URL: {e}")

            if sources_to_index:
                with st.spinner("Indexing..."):
                    for text, name in sources_to_index:
                        n = index_document(
                            st.session_state.collection, text, name, model
                        )
                        if name not in st.session_state.indexed_sources:
                            st.session_state.indexed_sources.append(name)
                        st.success(f"✓ {name} — {n} chunks indexed")
            elif not url_input.strip():
                st.warning("No files or URL provided.")

        # Show what's been indexed
        if st.session_state.indexed_sources:
            st.divider()
            st.subheader("Indexed Sources")
            for src in st.session_state.indexed_sources:
                st.caption(f"• {src}")
            st.caption(f"Total chunks: {st.session_state.collection.count()}")

        # Settings
        st.divider()
        st.subheader("⚙️ Settings")
        n_chunks = st.slider("Chunks to retrieve (k)", 1, 8, DEFAULT_N_CHUNKS)
        threshold = st.slider(
            "Relevance threshold",
            0.3, 1.0, DEFAULT_THRESHOLD, step=0.05,
            help="Chunks with distance above this are considered irrelevant and discarded."
        )

    return n_chunks, threshold


# ---------------------------------------------------------------------------
# UI — Main chat area
# ---------------------------------------------------------------------------

def render_chat():
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            # Show retrieved chunks in an expander for assistant messages
            if msg["role"] == "assistant" and msg.get("chunks"):
                with st.expander(f"📄 Retrieved chunks ({len(msg['chunks'])})"):
                    for i, chunk in enumerate(msg["chunks"]):
                        st.caption(f"**Chunk {i+1}** · source: `{chunk['source']}` · distance: `{chunk['distance']}`")
                        st.markdown(chunk["text"])
                        if i < len(msg["chunks"]) - 1:
                            st.divider()


# ---------------------------------------------------------------------------
# App entry point
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(
        page_title="RAG Document Q&A",
        page_icon="🔍",
        layout="wide",
    )

    # Check for API key
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        st.error(
            "**GROQ_API_KEY not found.**\n\n"
            "Set it before launching: `export GROQ_API_KEY='gsk_...'`"
        )
        st.stop()

    groq_client = Groq(api_key=api_key)
    model = load_embedding_model()

    init_session_state()

    # Page header
    st.title("🔍 RAG Document Q&A")
    st.caption("Upload documents in the sidebar, then ask questions below.")

    # Sidebar
    n_chunks, threshold = render_sidebar(model)

    # Chat area
    render_chat()

    # Clear chat button
    if st.session_state.messages:
        if st.button("🗑 Clear chat", key="clear"):
            st.session_state.messages = []
            st.rerun()

    # Chat input
    if question := st.chat_input("Ask a question about your documents..."):
        # Render user message immediately
        st.session_state.messages.append({"role": "user", "content": question, "chunks": []})
        with st.chat_message("user"):
            st.markdown(question)

        # Generate answer
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                answer, chunks = rag_query(
                    question,
                    st.session_state.collection,
                    model,
                    groq_client,
                    n_chunks=n_chunks,
                    threshold=threshold,
                )
            st.markdown(answer)
            if chunks:
                with st.expander(f"📄 Retrieved chunks ({len(chunks)})"):
                    for i, chunk in enumerate(chunks):
                        st.caption(f"**Chunk {i+1}** · source: `{chunk['source']}` · distance: `{chunk['distance']}`")
                        st.markdown(chunk["text"])
                        if i < len(chunks) - 1:
                            st.divider()

        # Persist to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "chunks": chunks,
        })


if __name__ == "__main__":
    main()
