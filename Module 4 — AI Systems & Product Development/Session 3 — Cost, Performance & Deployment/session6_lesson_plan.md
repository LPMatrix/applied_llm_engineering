# Session 6 — Lesson Plan: Cost, Performance & Deployment
**Module 4 · AI Systems & Product Development · Bootcamp**

---

## Session at a Glance

| | |
|---|---|
| **Duration** | 3 hours |
| **Format** | Notebook (Part 1) + hands-on terminal work (Part 2) |
| **Prerequisites** | Sessions 3–5 complete. `app.py` from Session 4 must be working locally. |
| **Deliverable** | An optimised `app.py` deployed to a public URL on Streamlit Cloud |

---

## Learning Objectives

By the end of this session, students should be able to:

1. Measure and interpret token usage across a RAG pipeline
2. Apply three practical cost-reduction techniques: embedding cache, response cache, and model tiering
3. Identify the performance bottlenecks in a RAG app and know what to do about each
4. Deploy a Streamlit app to Streamlit Cloud with a working environment variable for the Groq API key
5. Explain what a `requirements.txt` is and why it's necessary for deployment

---

## Timing Breakdown

| Block | Duration | What happens |
|---|---|---|
| **0. Framing** | 10 min | Why cost and performance matter even on free tiers. What "production-ready" means. |
| **1. Measuring cost** | 25 min | Token counting, cost estimation, profiling where time is spent. |
| **2. Optimisation techniques** | 45 min | Embedding cache, response cache, model tiering. Live benchmarks. |
| **3. Deployment prep** | 20 min | `requirements.txt`, `.gitignore`, environment variables, project structure. |
| **4. Deploy to Streamlit Cloud** | 40 min | GitHub repo → Streamlit Cloud → live URL. |
| **5. Wrap-up: what's next** | 20 min | Production gaps, what frameworks exist, where to go from here. |

---

## The Core Narrative (Tell This Story)

> *"The difference between a prototype and a product isn't the code. It's that a product keeps working when you're not in the room — for other people, on other machines, at three in the morning."*

The app works on localhost. That's a prototype. Today's session is about the gap between that and something you can share a URL to. Two things close that gap: making it fast and cheap enough to sustain, and putting it somewhere that isn't your laptop.

Frame cost not as an abstract concern but as something that bites quickly. A naive RAG pipeline calling `sentence-transformers` for every query is slow. One that re-embeds identical queries is wasteful. An agent that calls `llama-3.1-70b` for every tool call is expensive. These are the specific things we fix today.

---

## Block-by-Block Instructor Notes

### Block 0 · Framing (10 min)

Open with a concrete scenario: *"You share your app with 10 people. Each person asks 5 questions. That's 50 queries. If each query takes 4 seconds and calls the LLM twice, that's 400 seconds of LLM time and potentially hundreds of thousands of tokens. On Groq's free tier that might be fine. On a paid API at $0.10/1M tokens it's a few cents. But if your app goes viral…"*

Students at this level often assume free tiers are unlimited. Correct that early. Even Groq's free tier has rate limits — tokens per minute, requests per minute. Understanding where those constraints live helps them build apps that degrade gracefully rather than crashing.

**Define the two dimensions:**
- **Cost** — how many tokens consumed per query
- **Latency** — how many milliseconds between question and answer

They're related but different. A cached response has zero latency and zero LLM token cost but requires memory/disk. An embedding cache reduces compute but not LLM cost. Students should be able to distinguish which technique addresses which dimension.

### Block 1 · Measuring Cost (25 min)

Before optimising, measure. Show students how to extract token counts from Groq responses and accumulate them across a session.

```python
# Every Groq response has usage stats
response.usage.prompt_tokens
response.usage.completion_tokens
response.usage.total_tokens
```

Build a simple `CostTracker` class that wraps the Groq client and accumulates token counts. Students add it to their pipeline and run a few queries — then read the totals.

**Profiling latency:** use `time.perf_counter()` around the three expensive operations:
1. Embedding the query (SentenceTransformer)
2. ChromaDB search
3. Groq API call

In a typical setup, the Groq call is the longest. The embedding and ChromaDB search are fast locally. Show the actual numbers — they're often surprising to students.

### Block 2 · Optimisation Techniques (45 min)

Cover three techniques in order of implementation complexity.

**Technique 1: Embedding Cache**

The same query submitted twice should not re-run `model.encode()`. Use a simple dict cache keyed on the query string. This is particularly impactful in the agent loop where tool calls may trigger multiple embed operations.

```python
_embed_cache: dict[str, list[float]] = {}

def embed_with_cache(text: str, model) -> list[float]:
    if text not in _embed_cache:
        _embed_cache[text] = model.encode([text]).tolist()[0]
    return _embed_cache[text]
```

Note the limitations: this is an in-process cache — it resets when the app restarts. For a production app you'd use Redis or a persistent key-value store. That's out of scope here, but name it so students know it exists.

**Technique 2: Response Cache**

Identical questions should return the same answer without calling the LLM. Use `functools.lru_cache` or a simple dict. Demonstrate with a timer — students see the difference between first query (LLM call) and second identical query (instant).

```python
_response_cache: dict[str, str] = {}

def rag_query_cached(question: str, ...) -> tuple[str, list]:
    if question in _response_cache:
        return _response_cache[question], []
    answer, sources = rag_query(question, ...)
    _response_cache[question] = answer
    return answer, sources
```

**Discussion question:** *"Should you cache responses in a Q&A app that indexes new documents?"* No — if the documents change, cached answers become stale. Good place to introduce cache invalidation as a concept without going deep.

**Technique 3: Model Tiering**

Not every query needs the same model. A simple factual lookup from well-indexed documents might be answered perfectly by `llama-3.1-8b-instant`. A complex reasoning question across multiple sources might benefit from a larger model.

Show the Groq model options and their speed/quality tradeoffs:

| Model | Speed | Best for |
|---|---|---|
| `llama-3.1-8b-instant` | Very fast | Simple retrieval, direct answers |
| `llama-3.1-70b-versatile` | Slower | Complex reasoning, synthesis across sources |
| `llama3-groq-8b-8192-tool-use-preview` | Fast | Agent tool use specifically |

For the bootcamp, `8b-instant` is fine for everything. But students should understand the tradeoff exists — this pays off when they're building production systems.

### Block 3 · Deployment Prep (20 min)

Before deploying, the project needs to be in shape. Cover these four things:

**`requirements.txt`** — lists Python packages and versions needed to run the app. Without it, Streamlit Cloud doesn't know what to install.

```
streamlit
sentence-transformers
chromadb
groq
requests
beautifulsoup4
nltk
```

Pin versions for anything that has broken compatibility in the past (`chromadb`, `sentence-transformers`). Show how to get current versions with `pip freeze | grep <package>`.

**`.gitignore`** — what not to commit. Emphasise: never commit API keys. ChromaDB data folders. `.env` files. Python cache. Show a minimal `.gitignore` for Python projects.

**Environment variables** — Streamlit Cloud provides a secrets management UI. Show them where to find it (App settings → Secrets). The format is TOML:
```toml
GROQ_API_KEY = "gsk_..."
```

And how to read it in code: `os.environ.get("GROQ_API_KEY")` — exactly what `app.py` already does.

**Project structure check** — `app.py` must be at the repo root for Streamlit Cloud's default configuration. If it's nested in a subfolder, you specify it in the deployment settings.

### Block 4 · Deploy to Streamlit Cloud (40 min)

Walk through the steps live:

1. Create a GitHub repo (if students don't have one, create one now)
2. Add `app.py`, `requirements.txt`, `.gitignore`
3. `git init`, `git add`, `git commit`, `git push`
4. Go to `share.streamlit.io` → New app → Connect GitHub → select repo and file
5. Add Groq API key in Secrets
6. Deploy → watch the build logs → get the URL

**This block will have issues.** Common ones:

- Missing package in `requirements.txt` (build fails with ImportError) → add it, push, redeploy
- ChromaDB version conflicts → pin `chromadb==0.4.x` or the version they tested with
- `sentence-transformers` downloading the model on first cold start → cold starts are slow; explain this is expected
- NLTK data not downloaded on the server → add `nltk.download()` calls with `quiet=True` at app startup (already in `app.py`, but students may have removed them)

Budget 40 minutes but be prepared to spend more. Deployment debugging is a real skill — experiencing and resolving a failed deployment is more valuable than a smooth demo.

### Block 5 · Wrap-up: What's Next (20 min)

Cover what a production version of this app would need that we haven't built:

- **Authentication** — who can use this app? (Streamlit has experimental auth; for real auth look at Clerk, Auth0)
- **Persistent storage** — ChromaDB in-memory resets on restart; production needs a persistent vector DB (Pinecone, Qdrant, or ChromaDB with a mounted volume)
- **Rate limiting** — protect against abuse and accidental runaway costs
- **Error handling** — Groq rate limit errors, network failures, malformed documents
- **Observability** — logging, tracing (LangSmith, Langfuse), cost monitoring

Then: where to go from here. Point students to resources for going deeper:
- LangChain / LangGraph for more sophisticated agent patterns
- FastAPI for when they outgrow Streamlit
- Pinecone / Qdrant docs for production vector databases
- Groq's model catalogue for exploring other models

Close with the full picture of what they've built across Module 3 + Module 4 and the arc from embeddings → retrieval → RAG → Streamlit → agents → deployment.

---

## Common Misconceptions to Pre-empt

| Misconception | Correction |
|---|---|
| "Free tier means unlimited" | All free tiers have rate limits. Groq's free tier has RPM and TPM limits. Build with this in mind. |
| "My `.env` file is safe to commit" | Never. `.env` files must be in `.gitignore`. API keys in git history are permanently compromised. |
| "Deployment is a one-time thing" | Every push to the connected branch triggers a redeployment on Streamlit Cloud. That's a feature, not a bug. |
| "A bigger model is always better" | Speed and cost are real constraints. `8b-instant` handles most RAG tasks well. Reach for `70b` only when you have evidence that it's needed. |
| "ChromaDB in-memory is fine for production" | Fine for demos. In production, every restart wipes the index — users would have to re-upload all documents. |

---

## Dependencies

```bash
# Already installed. For deployment only:
pip freeze | grep -E "streamlit|chromadb|sentence-transformers|groq|beautifulsoup4|nltk|requests"
```

Students need: a GitHub account, a Streamlit Cloud account (free at share.streamlit.io — sign in with GitHub).

---

## Files Produced This Session

```
Session 6 — Cost, Performance & Deployment/
├── session6_lesson_plan.md          ← this file
├── session6_cost_performance.ipynb  ← optimisation techniques notebook
├── deployment_guide.md              ← step-by-step deployment reference
└── requirements.txt                 ← dependency file for Streamlit Cloud
```

---

## Assessment Signal

A student has understood this session if they can answer:

1. What are two techniques for reducing the number of LLM API calls per user query?
2. Why can't you commit your Groq API key to a public GitHub repo, and where does Streamlit Cloud expect it instead?
3. If your deployed app crashes on startup with `ModuleNotFoundError: No module named 'groq'`, what's the most likely cause and how do you fix it?
