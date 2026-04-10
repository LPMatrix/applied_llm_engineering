# Session 4 — Lesson Plan: Research Assistant Capstone
**Module 4 · AI Systems & Product Development · Bootcamp**

---

## Session at a Glance

| | |
|---|---|
| **Duration** | 2 hours |
| **Format** | Deployment (45 min) → capstone build (60 min) → demo (15 min) |
| **Prerequisites** | Sessions 1–3 of Module 4 complete. `app.py` runs locally. GitHub account. Streamlit Cloud account. |
| **Deliverable** | A deployed AI Research Assistant accessible at a public Streamlit Cloud URL |

---

## Learning Objectives

By the end of this session, students should be able to:

1. Deploy a Streamlit app to Streamlit Cloud from a GitHub repository
2. Explain what a `requirements.txt` is and what happens if a package is missing
3. Build and run the Module 4 capstone: an AI Research Assistant that searches documents and the web to produce a structured report

---

## Timing Breakdown

| Block | Duration | What happens |
|---|---|---|
| **0. Recap** | 5 min | The full arc: from embeddings in Session 1 to a deployable agent app. |
| **1. Deploy** | 40 min | GitHub repo → Streamlit Cloud → live URL. Troubleshoot together. |
| **2. Capstone build** | 60 min | Students extend `app.py` into a Research Assistant with a structured report output. |
| **3. Demo** | 15 min | Each student shares their public URL. Class stress-tests each other's deployments. |

---

## The Core Narrative (Tell This Story)

> *"A URL changes everything. Up to now, this app lived on your machine. Today you give it an address. Anyone in the world can use what you built."*

Deployment is the moment a prototype becomes a product. It's also where most beginners discover that "it works on my machine" is not a complete sentence. Dependency versions, environment variables, missing NLTK data — all of these become real the moment someone else's server tries to run your code.

Treat the debugging that happens during deployment not as an obstacle but as the lesson. The error messages students see on Streamlit Cloud's build logs are the same category of error they'll see in every professional deployment they ever do. Learning to read them now is valuable.

---

## Block-by-Block Instructor Notes

### Block 0 · Recap (5 min)

Draw the full arc on the board: embeddings → retrieval → RAG → Streamlit app → agents → cost optimisation → deployment. Today closes the loop on Module 4.

Ask: *"What would it take for someone who has never heard of ChromaDB to use what you've built?"* The answer is a URL, a document upload button, and a text box. That's what the app already is. Today you just put it on a server.

### Block 1 · Deploy (40 min)

Walk students through the deployment guide from Session 6. The steps are:
1. Create a GitHub repo
2. Add `app.py`, `requirements.txt`, `.gitignore`
3. Push to GitHub
4. Connect to Streamlit Cloud → add Groq API key as a secret → deploy

**This will go wrong for some students.** That's fine. The most common failures and their fixes are documented in `deployment_guide.md`. Walk the room. Prioritise getting everyone to a deployed URL — even if the app has minor issues — over perfection.

**Time check at 30 minutes:** if a student hasn't reached a live URL by then, pair them with someone who has. The capstone build is more important than spending the whole block on a single dependency conflict.

**Cold start note:** the first load after deployment takes 20–60 seconds while the server loads the embedding model. Tell students to expect this and not panic.

### Block 2 · Capstone Build (60 min)

Students extend the `app.py` from Session 4 into an AI Research Assistant. The assistant takes a research topic and produces a structured report with three sections: Summary, Key Findings, and Sources.

This is a guided extension, not a blank-page build. The `research_assistant.py` file provides the core `research_report()` function. Students run it, read the output, and then modify at least one thing — the report structure, the number of sources, the prompt, or the output format.

The spec:
1. Clone `research_assistant.py` and run it with a topic of your choice
2. Read the generated report — is it accurate? Well-structured? Does it cite sources?
3. Make one meaningful change to the system (prompt, structure, k, or tool set) and re-run
4. Deploy the updated version

### Block 3 · Demo (15 min)

Students post their Streamlit Cloud URLs in the group chat. Class picks two or three to demo live — give them a research topic neither student chose and watch the agent work.

Close by naming what they've built across the two modules: a RAG indexing pipeline, a generation layer, a browser UI, an agent with tool use, cost optimisation, and a deployed product. That is a complete AI system.

---

## Assessment Signal

A student has understood this session if they can answer:

1. Your deployed app fails with `ModuleNotFoundError: No module named 'nltk'`. What do you do?
2. A user asks your Research Assistant about a topic that's not in any indexed document and not available on a URL they provide. What should the app do?
3. What is the difference between what happens when you run `streamlit run app.py` locally vs. what Streamlit Cloud does when it deploys your app?
