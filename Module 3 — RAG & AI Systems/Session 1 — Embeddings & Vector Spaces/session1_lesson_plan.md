# Session 1 — Lesson Plan: Embeddings & Vector Spaces
**Module 3 · RAG & AI Systems · Bootcamp**

---

## Session at a Glance

| | |
|---|---|
| **Duration** | 2 hours |
| **Format** | Live-coding Jupyter notebook |
| **Prerequisites** | Python basics (lists, functions, loops). No AI/ML background required. |
| **Deliverable** | A working ChromaDB collection with embedded sentences that students can query by semantic similarity |

---

## Learning Objectives

By the end of this session, students should be able to:

1. Explain what an embedding is in plain language — no linear algebra required
2. Use `sentence-transformers` to convert text into embedding vectors
3. Compute cosine similarity between two embeddings and interpret the result
4. Visualise a group of embeddings in 2D using PCA and explain what the clusters mean
5. Create a ChromaDB collection, add documents, and retrieve the most similar ones with a query

---

## Timing Breakdown

| Block | Duration | What happens |
|---|---|---|
| **0. Framing** | 10 min | What the module builds. Why embeddings are the foundation of everything. |
| **1. What is an embedding?** | 20 min | The intuition. From words to coordinates. |
| **2. Your first embeddings** | 20 min | `sentence-transformers` in action. Inspect the vectors. |
| **3. Cosine similarity** | 20 min | Measuring meaning-distance. Live experiments. |
| **4. PCA visualisation** | 20 min | Seeing clusters. Why similar sentences group together. |
| **5. ChromaDB intro** | 25 min | Store embeddings, query by similarity. The vector database pattern. |
| **6. Wrap-up** | 5 min | What Session 2 builds on top of this. |

---

## The Core Narrative (Tell This Story)

> *"A computer doesn't know that 'dog' and 'puppy' are related. It only knows bytes. An embedding is the translation layer — it converts meaning into coordinates, so that related things end up close together in space."*

This session is about building that intuition. Not the mathematics — the geometry. Two sentences that mean the same thing should live near each other. Two sentences about completely different things should be far apart. That's it. Everything else in the module — retrieval, RAG, agents — is built on top of that one idea.

Keep pulling students back to the geometry. When cosine similarity is high, the points are close. When PCA shows a cluster, those sentences share a meaning neighbourhood. When ChromaDB returns the top result, it found the nearest point.

---

## Block-by-Block Instructor Notes

### Block 0 · Framing (10 min)

Show the Module 3 arc on the board. This session is the foundation — without embeddings, there is no retrieval, no RAG, no vector database.

Ask: *"How does Google know that searching 'cheap flights' should also return results for 'affordable airfare'?"* The answer they'll try to give — keyword matching — is wrong and they probably know it. Embeddings are the real answer. You're teaching them how Google-level semantic search actually works at its core.

Close the framing with a concrete promise: *"By the end of today, you'll be able to search a collection of sentences using meaning — not keywords. You'll type a question you've never seen before and the system will find the most relevant sentence it has."*

### Block 1 · What is an Embedding? (20 min)

Do not start with code. Start with the analogy.

**The city map analogy:** imagine you mapped every word in the English language to a location on a giant map. You'd put 'dog' and 'cat' near each other (both small domestic animals). You'd put 'dog' and 'aircraft carrier' far apart. The map is the embedding space. The location is the embedding vector.

Then extend it: sentence embeddings aren't just for words — they capture the meaning of whole sentences. "The bank approved my loan" and "My loan application was accepted by the bank" should be almost at the same location on the map, even though they share only two words.

**Why numbers?** Because computers can compute distances between numbers. They can't compute distances between meanings directly. The embedding model learned — from billions of examples — which meanings are close and which are far, and encoded that as coordinates.

Draw this on the board: 3D space with a few labelled points. King, Queen, Man, Woman — show the classic "King - Man + Woman ≈ Queen" offset. This is the vector arithmetic demo that makes people's eyes light up. Do it with code in Block 2.

### Block 2 · Your First Embeddings (20 min)

This is where students first run `model.encode()`. Take the time to look at what comes out:

- It's a numpy array
- It has 384 dimensions (for `all-MiniLM-L6-v2`)
- The individual numbers are meaningless in isolation — only distances between vectors matter

Common student question: *"What does dimension 47 mean?"* Answer: nothing interpretable. The model learned a 384-dimensional representation that captures semantic relationships. The dimensions don't correspond to human-readable concepts. This is different from, say, a colour being represented as RGB — those dimensions have meaning. Embedding dimensions don't.

Good moment for the "minimum viable bull" framing: the model reduced all the richness of language to 384 numbers. It's a lossy compression of meaning, but it's good enough to capture the relationships that matter for retrieval.

### Block 3 · Cosine Similarity (20 min)

Why cosine similarity instead of Euclidean distance? Because we care about the *direction* a vector points, not how long it is. Two sentences could produce vectors of very different magnitudes (depending on sentence length) but point in nearly the same direction — meaning they're semantically similar.

Don't derive the formula. Show the intuition: two vectors pointing in the same direction → cosine = 1 (identical meaning). Perpendicular → cosine = 0 (unrelated). Opposite directions → cosine = -1 (opposite meaning).

**The live experiment:** have students guess similarity scores before running the code. Which pair is more similar: ("dog", "puppy") or ("dog", "sunset")? They should get this right. Then throw them a curveball: "The movie was not good" vs "The movie was great" — negative sentiment vs positive. The embeddings are similar (both about movie quality) but the meaning is opposite. This is an important limitation: cosine similarity captures topic, not sentiment or negation.

### Block 4 · PCA Visualisation (20 min)

PCA reduces 384 dimensions to 2 so we can plot it. Don't explain PCA deeply — one sentence: *"PCA finds the two directions in the high-dimensional space that capture the most variation, then projects everything onto those two directions."*

What matters is what students see: sentences about technology cluster together, sentences about food cluster together, etc. The clusters are meaningful even though no one told the model what category each sentence belongs to.

**The exercise:** students add 3 sentences of their own to the plot and predict where they'll land before running the cell. This makes the clustering intuition concrete and personal.

### Block 5 · ChromaDB Intro (25 min)

ChromaDB is the filing cabinet for embeddings. Three concepts to land:

1. **Collection** — like a table. Stores documents + their embeddings + optional metadata + IDs.
2. **Add** — you give it text, it stores the embedding.
3. **Query** — you give it a query string, it returns the most similar documents.

Walk through `collection.add()` and `collection.query()` slowly. The `n_results` parameter is important — students need to understand they're getting the top-k, not everything.

**The "aha" moment for this block:** query the collection with a sentence that was never added to it. The system still finds the closest match. That's semantic search — it doesn't need an exact keyword match. Run it twice with paraphrases of the same thing. Both should return the same top result.

---

## Common Misconceptions to Pre-empt

| Misconception | Correction |
|---|---|
| "Embeddings understand language like a human does" | They capture statistical patterns of co-occurrence from training data. The model has never 'understood' anything — it learned which things tend to appear in similar contexts. |
| "The individual dimensions have meaning" | They don't. Only distances and directions between vectors are interpretable. |
| "Cosine similarity = 1 means the sentences are identical" | It means they're semantically identical — same meaning, possibly different words. Two identical sentences will score 1.0, but so might two paraphrases. |
| "ChromaDB is storing my text" | It stores both the text and the embedding. Retrieval uses the embedding (vector search). The text is stored so you can read the result. |
| "PCA is how ChromaDB works internally" | No. PCA is just for visualisation. ChromaDB uses HNSW (Hierarchical Navigable Small World) — an approximate nearest-neighbour index that's much faster than comparing every vector to every other. |

---

## Dependencies

```bash
pip install sentence-transformers chromadb matplotlib scikit-learn
```

---

## Assessment Signal

A student has understood this session if they can answer:

1. Two sentences have a cosine similarity of 0.92. What does that mean in plain language?
2. Why do we use cosine similarity instead of just measuring the straight-line distance between two embedding vectors?
3. You add 100 documents to a ChromaDB collection and query it with a sentence that isn't one of the 100. What does ChromaDB return, and how does it decide?
