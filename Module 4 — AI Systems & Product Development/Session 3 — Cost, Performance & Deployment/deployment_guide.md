# Deployment Guide: Streamlit Cloud
**Session 6 · Module 4 · RAG & AI Systems Bootcamp**

---

## Overview

We'll deploy `app.py` from Session 4 to Streamlit Cloud. The result is a public URL you can share with anyone.

**What you need before starting:**
- A working `app.py` that runs locally with `streamlit run app.py`
- A GitHub account (free at github.com)
- A Streamlit Cloud account (free at share.streamlit.io — sign in with GitHub)
- Your Groq API key

---

## Step 1 — Prepare Your Project Files

Your deployment folder needs exactly these files:

```
my-rag-app/
├── app.py              ← the Streamlit app from Session 4
├── requirements.txt    ← Python dependencies
└── .gitignore          ← what NOT to commit
```

### `requirements.txt`

Run this in your terminal to get the exact versions installed in your environment:

```bash
pip show streamlit sentence-transformers chromadb groq requests beautifulsoup4 nltk | grep -E "^(Name|Version):"
```

Then create `requirements.txt` with those versions pinned:

```
streamlit==1.35.0
sentence-transformers==3.0.1
chromadb==0.5.3
groq==0.9.0
requests==2.32.3
beautifulsoup4==4.12.3
nltk==3.8.1
```

> **Important:** use the actual versions from your environment, not the examples above. Version mismatches are the most common deployment failure.

### `.gitignore`

Create a `.gitignore` file with this content:

```
# Python
__pycache__/
*.pyc
*.pyo
.env
venv/
.venv/

# ChromaDB data (too large to commit, rebuilt at runtime)
chroma_*/

# Secrets (NEVER commit these)
.env
secrets.toml
*.key

# Jupyter
.ipynb_checkpoints/

# macOS
.DS_Store
```

> **Never commit your API key.** If you accidentally commit a secret to a public repo, rotate the key immediately — it's compromised the moment it touches GitHub's servers.

---

## Step 2 — Create a GitHub Repository

1. Go to [github.com/new](https://github.com/new)
2. Name it something like `rag-document-qa`
3. Set it to **Public** (Streamlit Cloud's free tier requires a public repo)
4. Do NOT initialise with a README — you'll push your own files

Then from your project folder in the terminal:

```bash
cd path/to/my-rag-app

git init
git add app.py requirements.txt .gitignore
git commit -m "Initial deploy: RAG Document Q&A app"

git remote add origin https://github.com/YOUR_USERNAME/rag-document-qa.git
git branch -M main
git push -u origin main
```

Verify the push worked by visiting your repo on GitHub. You should see the three files.

---

## Step 3 — Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
2. Click **"New app"**
3. In the **Repository** field, select your `rag-document-qa` repo
4. **Branch:** `main`
5. **Main file path:** `app.py`
6. Click **"Advanced settings"** before deploying — you need to add your API key here

### Adding your Groq API key

In Advanced settings, find the **Secrets** section. Add your key in TOML format:

```toml
GROQ_API_KEY = "gsk_your_actual_key_here"
```

This is how Streamlit Cloud securely passes environment variables to your app. Your `app.py` reads it with `os.environ.get("GROQ_API_KEY")` — no changes needed.

7. Click **"Deploy!"**

---

## Step 4 — Watch the Build Logs

Streamlit Cloud shows a live build log. You'll see it:

1. Clone your repo
2. Install packages from `requirements.txt` (this takes 2–4 minutes on first deploy)
3. Start the app

**If the build fails**, the most common reasons are:

| Error in logs | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'X'` | Add `X` to `requirements.txt`, push, redeploy |
| `ERROR: Could not find a version that satisfies the requirement X==Y.Z` | The version doesn't exist on PyPI — remove the version pin or use a valid version |
| `NLTK punkt not found` | Already handled in `app.py` with `nltk.download()` calls at startup |
| App starts but crashes immediately | Check the Streamlit Cloud logs for the actual Python traceback |

---

## Step 5 — Test Your Live App

Once deployed, Streamlit Cloud gives you a URL like:

```
https://your-username-rag-document-qa-app-xyz123.streamlit.app
```

Open it in a browser (not your own machine). Test the full workflow:

1. Upload a `.txt` or `.md` file, or paste a URL
2. Click "Index"
3. Ask a question about the document
4. Verify the answer cites sources correctly
5. Ask an off-topic question — verify the app says it doesn't know

If everything works, share the URL.

---

## Redeployment

Every time you push to the `main` branch, Streamlit Cloud automatically redeploys. The workflow for updates:

```bash
# Make changes to app.py
git add app.py
git commit -m "Fix: improved relevance threshold default"
git push
```

Streamlit Cloud picks up the push within a minute and redeploys. You can watch it in the dashboard.

---

## Understanding the Limitations of This Deployment

The deployed app works but has some constraints you should tell your users about:

**ChromaDB is in-memory.** Every time Streamlit Cloud restarts the app (which happens after a period of inactivity — typically 7 days on the free tier), the document index is wiped. Users need to re-upload documents each session. This is expected behaviour for a demo app.

**Cold starts are slow.** The first request after a period of inactivity triggers a cold start — the server wakes up, loads the embedding model (~500MB), and then processes the query. This can take 10–30 seconds. Subsequent queries are fast.

**Single-user sessions.** Each browser tab gets its own `session_state`. Two users can use the app simultaneously but their document indexes and chat histories are completely separate.

---

## Going Further (Post-Bootcamp)

When you're ready to move beyond this setup:

| Need | Solution |
|---|---|
| Persistent document storage across restarts | ChromaDB with a mounted volume, or Pinecone / Qdrant |
| User authentication | Streamlit's experimental `st.experimental_user`, or Clerk/Auth0 via FastAPI |
| Higher traffic | Migrate from Streamlit to FastAPI + React frontend |
| Production monitoring | LangSmith or Langfuse for tracing; Grafana for infrastructure |
| Cheaper/faster inference | Cache aggressively; evaluate whether a local model (Ollama) fits your latency budget |
