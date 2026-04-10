# Session 4 — Lesson Plan: Building a Streamlit RAG App
**Module 4 · AI Systems & Product Development · Bootcamp**

---

## Session at a Glance

| | |
|---|---|
| **Duration** | 3 hours |
| **Format** | Tutorial notebook → live `app.py` build |
| **Prerequisites** | Sessions 2 & 3 complete. Students must understand `rag_query()` and have a working Groq API key. |
| **Deliverable** | A running Streamlit app: upload a document, ask questions, get cited answers — usable in a browser by anyone |

---

## Learning Objectives

By the end of this session, students should be able to:

1. Explain the difference between a notebook prototype and a deployable app
2. Build basic Streamlit UIs: text inputs, buttons, file uploaders, sidebars, chat messages
3. Use `st.session_state` to persist data across user interactions
4. Integrate the full RAG pipeline (Sessions 2 & 3) into a Streamlit app
5. Run the app locally and share it on their local network

---

## Timing Breakdown

| Block | Duration | What happens |
|---|---|---|
| **0. Framing** | 10 min | Why notebooks aren't products. What Streamlit is and isn't. |
| **1. Streamlit basics** | 40 min | Tutorial notebook: widgets, layout, session state. Students run mini-apps. |
| **2. App architecture** | 15 min | Walk through the app design before writing a line. |
| **3. Build the app** | 60 min | Live-code `app.py` together. Students follow along and run it. |
| **4. Exercise** | 30 min | Students add one feature of their choice to the app. |
| **5. Wrap-up & preview** | 10 min | What makes an AI app production-ready. Preview Session 5: agents. |

---

## The Core Narrative (Tell This Story)

> *"A notebook is a laboratory. The app is the product you ship to the person who doesn't care how it works — they just want to ask their question and get an answer."*

The pipeline from Sessions 2 and 3 is complete and correct. Today's job is entirely about the wrapper — how do we put a door on the laboratory so someone else can walk in? Streamlit is that door. It's not the most powerful UI framework, but it has the best ratio of effort to result for Python developers who are not frontend engineers.

The key mental shift: **the user of this app is not you.** They won't have Jupyter. They don't know what ChromaDB is. They have a document and a question. Your job is to make that workflow as frictionless as possible.

---

## Block-by-Block Instructor Notes

### Block 0 · Framing (10 min)

Ask the class: *"Who here could use the notebook you built last session without me walking them through it?"* The honest answer is probably: no one outside this room.

Then show the finished app running. Let students see what they're building before they build it. This is a powerful motivator — especially for students who aren't sure why they're learning this.

Two things to set expectations on upfront:

1. **Streamlit re-runs the entire script on every user action.** This is the most confusing thing about Streamlit for people coming from React/JavaScript. Walk through it explicitly early — it explains why `session_state` is necessary.

2. **Streamlit is not for production at scale.** It's a prototyping tool and internal-tool builder. It's ideal for demos, bootcamp projects, and small-team tools. For high-traffic production apps, you'd use FastAPI + a proper frontend. But for the purposes of this course, it's perfect.

### Block 1 · Streamlit Basics (40 min)

Work through the tutorial notebook. The concepts to cover, in order:

**Displaying content:**
- `st.title()`, `st.header()`, `st.write()`, `st.markdown()`
- `st.code()` for displaying code blocks

**Getting input:**
- `st.text_input()` — single line
- `st.text_area()` — multi-line
- `st.button()` — triggers re-run
- `st.file_uploader()` — returns a file-like object

**Layout:**
- `st.sidebar` — anything in `with st.sidebar:` goes to the left panel
- `st.columns()` — side-by-side layout
- `st.expander()` — collapsible section, great for showing retrieved chunks

**State:**
- `st.session_state` — a dictionary that persists across re-runs
- Demo: a counter button that actually increments (without session_state it resets every click)

**Chat interface (new in Streamlit 1.23+):**
- `st.chat_input()` — the chat text box that sits at the bottom
- `st.chat_message("user")` and `st.chat_message("assistant")` — renders message bubbles

**Common student confusion:** they put a `st.button()` inside an `if st.button()` block and wonder why it doesn't work. Explain that `st.button()` returns `True` only on the exact re-run triggered by clicking it.

### Block 2 · App Architecture (15 min)

Before writing `app.py`, draw the architecture on the board. This prevents students from writing themselves into a corner.

```
sidebar
├── Document source selector (file upload / URL)
├── "Index document" button
└── Status: N chunks indexed

main area
├── Chat history (rendered from session_state)
└── Chat input box (at bottom)

session_state
├── messages: list of {role, content, sources}
├── collection: ChromaDB collection (persisted across re-runs)
└── indexed_sources: list of source names already indexed
```

Key architectural decisions to explain:

1. **The ChromaDB collection lives in `session_state`.** If you create it fresh every re-run, all indexed data is lost. `st.cache_resource` is the alternative for true persistence, but `session_state` is simpler to reason about at this stage.

2. **Indexing and querying are separate actions.** The sidebar handles indexing; the chat input handles querying. Keep them decoupled — a student's first instinct is often to put everything in one big button click.

3. **Chat history is a list of dicts.** Each message has a `role` ("user" or "assistant"), `content` (the text), and optionally `sources`. You render the whole list on every re-run. This is the standard Streamlit chat pattern.

### Block 3 · Build the App (60 min)

Build `app.py` live with the class, block by block. Suggested order:

1. Imports and constants
2. `@st.cache_resource` for loading the embedding model (load once, reuse)
3. Session state initialisation
4. Sidebar: file uploader + URL input + index button
5. Main area: render chat history
6. Chat input handler: call `rag_query()`, append to history, re-render

**Pace check:** building the chat history renderer is where students most often get confused by the re-run model. Take extra time here. Run the app with just the history rendering working before moving to the chat input.

**Run it early and often.** After every major block, run `streamlit run app.py` and show it. Students need to see incremental progress.

### Block 4 · Exercise (30 min)

Students add one feature from this list (their choice):

- **"Clear chat" button** that resets `session_state.messages`
- **Show retrieved chunks** in a collapsible `st.expander` under each assistant message
- **Document list** in the sidebar showing all indexed sources
- **Token counter** that tracks and displays how many tokens have been used across the session
- **(Stretch)** URL input in addition to file upload

Walk the room. Most common issues: `session_state` key errors (they forgot to initialise a key), and confusion about when code runs vs. when the page re-renders.

### Block 5 · Wrap-up & Preview (10 min)

- They now have a working AI application. That's not nothing.
- What's missing for a real product: authentication, error handling, persistent storage across sessions, rate limiting, proper deployment.
- Preview Session 5: agent patterns — what if the app could search the web, run code, or decide which tool to use to answer a question?

---

## Common Misconceptions to Pre-empt

| Misconception | Correction |
|---|---|
| "Streamlit re-runs are a bug" | They're the design. Every widget interaction triggers a full re-run. `session_state` is how you preserve state across runs. |
| "I should use `global` variables to share state" | Never. Everything in a global variable is reset on re-run. Use `session_state`. |
| "`st.cache_resource` and `st.cache_data` are the same" | `cache_resource` is for shared objects (models, DB connections) — loaded once, shared across all users. `cache_data` is for data — serialised, one copy per unique set of inputs. |
| "The app only works on my machine" | Correct for now. Session 6 covers deployment. But `streamlit run app.py --server.address 0.0.0.0` makes it accessible on the local network immediately. |

---

## Dependencies

```bash
pip install streamlit
```

`groq`, `sentence-transformers`, `chromadb`, `requests`, `beautifulsoup4` already installed.

---

## Files Produced This Session

```
Session 4 — Streamlit RAG App/
├── session4_lesson_plan.md        ← this file
├── session4_streamlit_basics.ipynb ← tutorial notebook
└── app.py                          ← the final Streamlit application
```

---

## Assessment Signal

A student has understood this session if they can answer:

1. Why does Streamlit re-run the whole script on every user action, and how does `session_state` help?
2. Why do we use `@st.cache_resource` for the embedding model but not for the chat history?
3. If a user uploads a new document and clicks "Index", what sequence of function calls happens before the UI updates?
