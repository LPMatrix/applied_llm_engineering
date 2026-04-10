# Session 3 — Lesson Plan: Completing the RAG Pipeline with Groq
**Module 3 · RAG & AI Systems · Bootcamp**

---

## Session at a Glance

| | |
|---|---|
| **Duration** | 2.5–3 hours |
| **Format** | Live-coding Jupyter notebook |
| **Prerequisites** | Session 2 complete — students must have a populated ChromaDB collection (`./chroma_session2/`) |
| **Deliverable** | A working end-to-end RAG system: type a question, get a grounded answer with cited sources |

---

## Learning Objectives

By the end of this session, students should be able to:

1. Make a basic call to the Groq API and understand what a chat completion response looks like
2. Explain the structure of a RAG prompt (system context, retrieved chunks, user question)
3. Build a `rag_query()` function that connects retrieval to generation
4. Implement a relevance threshold to prevent the LLM from hallucinating on low-quality retrievals
5. Include source citations in generated responses
6. Run an interactive query loop against their own indexed documents

---

## Timing Breakdown

| Block | Duration | What happens |
|---|---|---|
| **0. Recap** | 10 min | Recap Session 2 pipeline. Draw the full RAG diagram. Mark today's new piece. |
| **1. Groq basics** | 20 min | API key setup, first completion call, anatomy of a response. |
| **2. RAG prompt design** | 30 min | How to inject retrieved context. The system prompt. Prompt templates. |
| **3. Full RAG pipeline** | 35 min | `rag_query()` — retrieve → filter → prompt → generate. Live demo. |
| **4. Edge cases** | 20 min | Low-relevance retrieval. The "I don't know" response. |
| **5. Exercise** | 30 min | Students query their own indexed documents from Session 2. |
| **6. Wrap-up & preview** | 10 min | Preview Session 4: Streamlit UI — turning this notebook into a usable app. |

---

## The Core Narrative (Tell This Story)

> *"In Session 2 you built a filing cabinet — organized, indexed, searchable. Today we hire the person who sits at the cabinet, reads the relevant files you hand them, and writes the answer."*

The filing cabinet is ChromaDB. The person is the LLM. Your job as the engineer is to make sure the right files get pulled before the person is asked to answer. **The LLM is not the smart part here — the retrieval is.** A brilliant LLM with bad retrieval gives bad answers. A decent LLM with precise retrieval gives good ones.

This is the key mindset shift for this session, and it runs counter to how most students think about AI. They assume the magic is in the model. Correct that early.

---

## Block-by-Block Instructor Notes

### Block 0 · Recap (10 min)

Draw the full pipeline on the board:

```
Documents → Chunks → Embeddings → ChromaDB   [Session 2]
                                      ↓
Query → Embed Query → ChromaDB Search → Top-k Chunks
                                      ↓
                          Build Prompt (system + context + question)
                                      ↓
                          Groq API (llama-3.1-8b-instant)   [Session 3]
                                      ↓
                          Answer + Sources
```

Ask the class: *"What could go wrong between retrieval and generation?"* Common answers: wrong chunks retrieved, too many chunks overwhelming the prompt, LLM ignores the context and answers from memory. Validate all of them — you'll address each one today.

### Block 1 · Groq Basics (20 min)

**Setup:** students need a Groq API key. Direct them to `console.groq.com`. Free tier is sufficient for the bootcamp.

**Key point:** Groq is a hosted inference provider, not a model company. They run open-weight models (Meta's Llama, Mistral, etc.) fast. `llama-3.1-8b-instant` is the model; Groq is the engine.

**Walk through the anatomy of a chat completion response.** Students will be tempted to just call `response.choices[0].message.content` and move on — slow them down. Show them `usage` (token counts) and `model`. These matter for cost and debugging.

**Common issue:** students confuse `role: "system"` and `role: "user"`. Explain the metaphor: system is the briefing you give a contractor before they start work; user is what the client says in the meeting.

### Block 2 · RAG Prompt Design (30 min)

This block is where a lot of the "aha" moments happen. The prompt is not magic — it's a template. And the template has a specific job.

**A minimal RAG prompt structure:**
```
[SYSTEM]
You are a helpful assistant. Answer questions using ONLY the context provided below.
If the answer is not in the context, say you don't know — do not guess.

Context:
{chunk_1}
{chunk_2}
{chunk_3}

[USER]
{question}
```

**Discussion question:** *"Why do we tell the model to say 'I don't know' rather than guess?"* Because hallucination with false confidence is worse than an honest "I don't have that information." For document Q&A systems this is especially important — users may be relying on the answer.

**Discuss the tradeoff on number of chunks (k):** more context = more signal but also more noise and higher token cost. For `llama-3.1-8b-instant` with its 8k context window, 3–5 chunks of ~500 chars each is a sensible default.

**Do not turn this into a prompt engineering deep-dive.** That's a full session by itself. The goal here is for students to understand why the prompt is structured this way, not to optimise it.

### Block 3 · Full RAG Pipeline (35 min)

Build `rag_query()` live with the class. Write it step by step:

1. Embed the query
2. Search ChromaDB
3. Check relevance scores — filter if all distances above threshold
4. Format context string from returned chunks
5. Build messages array (system + user)
6. Call Groq API
7. Return answer + sources

**The relevance threshold is the most important design decision in this block.** Without it, the system will always answer, even when it has no relevant information. A distance of ~0.7+ (cosine) is typically "not relevant" — but this depends on your embedding model and corpus. Show students how to tune it empirically.

**Common issue:** students pass the wrong type to ChromaDB's `query_embeddings` (should be a list of lists, not a 1D list). Walk through this if it comes up.

### Block 4 · Edge Cases (20 min)

Run three kinds of queries with the class:

1. **On-topic, well-indexed** — should return a good answer with cited sources
2. **On-topic but thin** — question about something only briefly mentioned in the docs; answer should be partial or hedged
3. **Off-topic** — nothing relevant in the DB; system should say "I don't have information on this"

The contrast between cases 1 and 3 is the demonstration that the relevance filter is working. If case 3 returns a confident hallucinated answer, the filter threshold needs adjusting.

### Block 5 · Exercise (30 min)

Students run 5+ queries against their own documents from the Session 2 exercise. They should:

1. Find at least one query that returns a good grounded answer
2. Find at least one query where the system correctly declines to answer
3. (Stretch) Adjust the system prompt to change the LLM's tone (more formal, more concise, etc.) and observe the difference

Walk the room. Most common issues:
- ChromaDB collection path mismatch (they saved in a different directory)
- Groq API key not set as environment variable
- Forgetting to embed the query before passing to ChromaDB

### Block 6 · Wrap-up & Preview (10 min)

- The RAG pipeline is complete. They've built it from scratch.
- Right now it lives in a notebook. That's not useful to anyone who doesn't run Jupyter.
- Session 4: wrap this in Streamlit — a UI anyone can use in a browser.
- Show a 30-second demo of the finished Streamlit app if you have one ready.

---

## Common Misconceptions to Pre-empt

| Misconception | Correction |
|---|---|
| "The LLM knows what's in my documents" | It knows nothing — it can only use what you put in the prompt |
| "More chunks = better answers" | More chunks = more tokens = higher cost + more noise. 3–5 is the sweet spot for most cases |
| "If I use a bigger model it will hallucinate less" | Model size helps with reasoning quality, not with knowing facts it was never given. Retrieval quality is the lever. |
| "The system prompt is optional" | Without a system prompt constraining the LLM, it will use its general knowledge alongside your context — mixing sources in unpredictable ways |

---

## Dependencies

```bash
pip install groq
```

`sentence-transformers` and `chromadb` already installed from Session 2.

Students need a Groq API key from `console.groq.com` (free, no credit card required).

---

## Assessment Signal

A student has understood this session if they can answer:

1. What is the role of the system prompt in a RAG pipeline?
2. What happens if you skip the relevance threshold and a user asks an off-topic question?
3. Why does it matter which k chunks you retrieve — what changes if k=1 vs k=10?
