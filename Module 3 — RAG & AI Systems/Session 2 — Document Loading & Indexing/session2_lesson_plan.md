# Session 2 — Lesson Plan: Document Loading, Chunking & Indexing
**Module 3 · RAG & AI Systems · Bootcamp**

---

## Session at a Glance

| | |
|---|---|
| **Duration** | 2.5–3 hours (including exercises) |
| **Format** | Live-coding Jupyter notebook |
| **Prerequisites** | Session 1 complete (embeddings, cosine similarity, ChromaDB intro) |
| **Deliverable** | A populated ChromaDB collection students can query in Session 3 |

---

## Learning Objectives

By the end of this session, students should be able to:

1. Load text content from `.txt` files, `.md` files, and live URLs
2. Explain *why* we chunk documents before embedding them
3. Apply fixed-size and sentence-aware chunking strategies
4. Embed chunks using `sentence-transformers` and store them in ChromaDB with metadata
5. Query their index with a natural language question and retrieve relevant chunks

---

## Timing Breakdown

| Block | Duration | What happens |
|---|---|---|
| **0. Recap & framing** | 10 min | Connect Session 1 → Session 2. The "why" of RAG. |
| **1. Document loading** | 25 min | Load `.txt`, `.md`, URLs. Discuss real-world messiness. |
| **2. Chunking** | 35 min | Fixed-size chunking, overlap, sentence splitting. Students experiment. |
| **3. Embedding & storing** | 30 min | Embed chunks, attach metadata, upsert to ChromaDB. |
| **4. Retrieval smoke test** | 20 min | Query the collection, inspect results, discuss quality. |
| **5. Exercise** | 30 min | Students bring their own document and index it. |
| **6. Wrap-up & preview** | 10 min | Session 3 teaser: adding LLM generation (Groq) to complete the RAG pipeline. |

---

## The Core Narrative (Tell This Story)

> *"In Session 1, we learned that text has shape — it lives in a vector space. Today we answer: shape of what exactly? A whole book? A sentence? One paragraph?"*

The central tension to build is: **granularity vs. context**. A chunk too small loses meaning. A chunk too large buries the relevant signal. This isn't a problem with a clean answer — it's an engineering tradeoff. Get students to feel that tension before you give them the tools to manage it.

Use this analogy early: *"Chunking is like deciding how to index a textbook. You wouldn't index every word. You wouldn't index only chapter titles. You find the unit that, when someone finds it, gives them enough to be useful."*

---

## Block-by-Block Instructor Notes

### Block 0 · Recap & Framing (10 min)

- Quick show of hands: who can explain what an embedding is in one sentence?
- Draw the RAG pipeline on the board/slide:
  `Documents → Chunks → Embeddings → Vector DB → Query → Retrieved chunks → LLM → Answer`
- Tell them: *"Today we build everything left of the arrow. Session 3 adds the LLM."*

### Block 1 · Document Loading (25 min)

**Key concepts:** file I/O, HTTP requests, encoding issues, stripping noise from web content.

**Watch for:** students hitting encoding errors on Windows with `open()`. Always use `encoding="utf-8"`.

**Talking point on URLs:** Beautiful Soup gives you the DOM. The DOM is not the document. Walk students through what gets stripped (nav, scripts, ads) and why that matters for retrieval quality. This is a great place to say: *"Garbage in, garbage out — your retrieval is only as good as your text."*

**Common student question:** *"Why not just use the whole page?"*  
Answer: token limits, noise, cost. The LLM doesn't read the page — it reads what you hand it.

### Block 2 · Chunking (35 min)

This is the conceptual heart of the session. Take your time here.

**Fixed-size chunking:**
- Start with naive character splitting. Show why it breaks mid-sentence.
- Add overlap. Ask students: *"Why would overlap help retrieval?"* (Answer: a fact might straddle a chunk boundary.)

**Sentence-aware chunking:**
- Use `nltk.sent_tokenize` or a simple period-split as a lightweight alternative.
- Demonstrate how sentence boundaries preserve semantic integrity.

**The exercise within the block:** have students adjust chunk size from 200 → 500 → 1000 chars and observe how many chunks they get and what a few look like. Intuition-building, not correctness-testing.

**Do not introduce LangChain's `RecursiveCharacterTextSplitter` here.** It's a black box and students don't have the mental model yet. Teach the primitives.

### Block 3 · Embedding & Storing (30 min)

**Key point:** the model is the same one from Session 1. The only new thing is *what* we're embedding (chunks, not sentences) and *where* it goes (ChromaDB with metadata).

**Metadata is not optional — make this point explicitly.** Without metadata, a retrieved chunk is orphaned. Students should always store at minimum: source filename/URL, chunk index, chunk character offset.

**Upsert vs. insert:** explain that `collection.add()` will error on duplicate IDs. Using deterministic IDs (`{source}_{chunk_index}`) makes reruns safe.

**Pace check:** this block often runs long because students have errors adding to ChromaDB. Build in buffer or do it as a live demo first.

### Block 4 · Retrieval Smoke Test (20 min)

Run `collection.query()` with a natural language question. Inspect the returned documents and distances.

**Discussion questions to ask the class:**
- Does the top result look relevant? Why or why not?
- What happens if you query with something that isn't in your documents at all?
- How does the distance score change as results get less relevant?

This is a preview of what Session 3 will automate and extend. Don't over-explain — leave them curious.

### Block 5 · Exercise (30 min)

Students bring or are given a short document (a Wikipedia article, a blog post, a README). They run the full pipeline: load → chunk → embed → store → query. The deliverable is a working ChromaDB collection they'll reuse in Session 3.

Walk the room. Most common issues:
- ChromaDB collection name conflicts (have them use `get_or_create_collection`)
- Encoding errors on special characters in web content
- Embedding a list instead of a string (common when chunking goes wrong)

### Block 6 · Wrap-up & Preview (10 min)

- Summarise: we built the left half of the RAG pipeline today
- Preview Session 3: *"We'll plug Groq in. You'll ask questions in plain English and get answers backed by your documents."*
- Remind students to keep their ChromaDB collection — they'll need it

---

## Common Misconceptions to Pre-empt

| Misconception | Correction |
|---|---|
| "Bigger chunks = better, more context" | Larger chunks dilute relevance scores and often exceed LLM context windows |
| "The embedding model understands my question" | It maps it to a vector — proximity is semantic, not logical reasoning |
| "I need to re-embed if I query differently" | No — embeddings are fixed at index time; only the query is embedded fresh at retrieval time |
| "ChromaDB stores my original text" | Yes, in the `documents` field — but retrieval is done via vectors, not text search |

---

## Dependencies for This Session

```
pip install sentence-transformers chromadb requests beautifulsoup4 nltk
```

Students should already have `sentence-transformers` and `chromadb` from Session 1.

---

## Files / Assets Needed

- `sample_docs/` folder with:
  - `ai_overview.txt` — a short plain text explainer (~500 words)
  - `readme_sample.md` — a markdown README from any open-source project
- The notebook: `session2_document_indexing.ipynb`

---

## Assessment Signal

A student has understood this session if they can answer:
1. Why do we chunk before embedding, rather than embedding the whole document?
2. What does the `metadata` field in ChromaDB do, and why does it matter?
3. If your retrieval keeps returning irrelevant chunks, what are two things you'd change?
