# Session 4 — Lesson Plan: RAG Evaluation & Capstone
**Module 3 · RAG & AI Systems · Bootcamp**

---

## Session at a Glance

| | |
|---|---|
| **Duration** | 2 hours |
| **Format** | Notebook (45 min) → capstone build (75 min) |
| **Prerequisites** | Sessions 1–3 complete. Students have a working ChromaDB collection and `rag_query()` function. |
| **Deliverable** | A working AI Document Q&A system — the Module 3 sample project — built and demonstrated by each student |

---

## Learning Objectives

By the end of this session, students should be able to:

1. Evaluate retrieval quality using distance scores and qualitative checks
2. Identify the three most common RAG failure modes and diagnose which one is responsible when a query returns a bad answer
3. Build the Module 3 capstone project end-to-end: a notebook-based AI Document Q&A system that accepts student-chosen documents

---

## Timing Breakdown

| Block | Duration | What happens |
|---|---|---|
| **0. Recap** | 5 min | Thread all three sessions together. What the pipeline does end-to-end. |
| **1. RAG evaluation** | 40 min | Systematic quality checks: retrieval evaluation, generation evaluation, failure mode diagnosis. |
| **2. Capstone build** | 60 min | Students build the AI Document Q&A system against their own chosen documents. |
| **3. Show & tell** | 15 min | 2–3 students demo their system. Class asks hard questions — does it answer well? Does it fail gracefully? |

---

## The Core Narrative (Tell This Story)

> *"You can't improve what you can't measure. Before Module 4 turns this into a product, we need to know how good it actually is — and where it falls apart."*

Students have been building on faith that their pipeline works. Today we introduce skepticism. A good engineer questions their own system. We give them the tools to do that: not fancy academic benchmarks, but practical checks a developer can run in an afternoon.

Then the capstone: the payoff moment. Everything from the last three sessions converges into one system a student can show to someone and say "I built this."

---

## Block-by-Block Instructor Notes

### Block 0 · Recap (5 min)

Draw the complete pipeline one more time — quickly. Ask: *"At which point in this pipeline could the answer go wrong?"*

Collect answers and write them on the board. You should end up with the three failure modes before anyone has named them:
- Wrong chunks retrieved (retrieval problem)
- Right chunks retrieved but answer is wrong (generation problem)
- Right answer but wrong format / hallucinated source (prompt problem)

Tell them: that's the evaluation framework for today.

### Block 1 · RAG Evaluation (40 min)

Keep this practical. No academic metrics, no labelled test sets. Two things students can actually do:

**Retrieval evaluation (20 min):**

Run a set of questions where you know the answer is in the documents. Look at the returned chunks and ask:
- Is the relevant chunk in the top 3?
- What's the distance score of the correct chunk vs. the irrelevant ones?
- If the relevant chunk is at rank 3 but not rank 1, why?

Introduce the concept of a **test query set** — a small collection of question/expected-source pairs that students maintain and run after any pipeline change (new documents indexed, chunk size changed, etc.). This is the simplest possible form of regression testing.

**Generation evaluation (20 min):**

For the same query set, look at the generated answers:
- Does the answer accurately reflect what's in the chunk?
- Does it cite the correct source?
- Does it stay within the context or pull from general knowledge?

The "poison test": add a clearly false document to the index (e.g., "The sky is green and water is dry"). Ask a question whose answer conflicts between the fake doc and the real doc. Does the LLM get confused? Does it cite both? This demonstrates why retrieval quality is the single biggest lever — and why you should always know what's in your index.

**The three failure modes and their fixes:**

| Failure mode | Symptom | Fix |
|---|---|---|
| Retrieval failure | Top chunks don't contain the answer | Smaller chunk size, more overlap, or re-index with better document cleaning |
| Generation failure | Chunks are correct but answer is wrong | Tighten system prompt, add explicit "quote the source" instruction |
| Prompt failure | Answer is correct but uncited or hallucinated source | Add source citation requirement to system prompt, verify IDs in metadata |

### Block 2 · Capstone Build (60 min)

Students build the AI Document Q&A system from scratch in a notebook using documents of their own choosing. The only constraint: at least two different documents from at least two different sources (one local file, one URL, or two files on different topics).

The spec:
1. Index at least two documents
2. Define at least 5 test queries — mix of on-topic, cross-document, and off-topic
3. Run each query through the pipeline
4. For each result: note whether it's correct, which source it cited, and the distance scores of retrieved chunks
5. Identify one thing they'd change to improve the system

This is deliberately open-ended. Students who finish early can add a relevance threshold calibration pass or a multi-query loop.

Walk the room. The most common stumbling block is students picking documents that are too similar (the system can't tell which to cite) or too short (not enough content to chunk meaningfully). Redirect them early.

### Block 3 · Show & Tell (15 min)

Pick 2–3 students to demo. Ask the class to suggest questions — including off-topic ones. The goal is to stress-test each other's systems.

Close with: *"You just built a RAG system. Module 4 turns it into a product anyone can use."*

---

## Assessment Signal

A student has understood this session if they can answer:

1. You run a test query and the answer is wrong. How do you determine whether the problem is in retrieval or generation?
2. What is a test query set and why should you maintain one?
3. Your system returns a confident answer citing a source that doesn't contain that information. Which failure mode is this?
