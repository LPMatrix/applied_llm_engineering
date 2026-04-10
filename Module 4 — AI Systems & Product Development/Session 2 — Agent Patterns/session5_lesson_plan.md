# Session 5 — Lesson Plan: Agent Patterns & Tool Use
**Module 4 · AI Systems & Product Development · Bootcamp**

---

## Session at a Glance

| | |
|---|---|
| **Duration** | 3 hours |
| **Format** | Live-coding Jupyter notebook |
| **Prerequisites** | Sessions 3 & 4 complete. Students understand `rag_query()` and the Groq API. |
| **Deliverable** | A working agent that can decide between tools (document search vs. web fetch) to answer a question |

---

## Learning Objectives

By the end of this session, students should be able to:

1. Explain what an agent is in concrete terms: an LLM in a loop with access to tools
2. Define a tool for Groq's function-calling API (JSON schema format)
3. Parse a tool call from a Groq response and dispatch it to a Python function
4. Build a multi-turn agent loop that runs until the LLM produces a final answer
5. Recognise the difference between a single RAG query and an agent that can decide *how* to answer

---

## Timing Breakdown

| Block | Duration | What happens |
|---|---|---|
| **0. Framing** | 15 min | What an agent is. Where RAG ends and agents begin. |
| **1. Tool calling basics** | 30 min | Define a tool. Send it to Groq. Parse the response. |
| **2. Tool dispatch** | 20 min | Call the right Python function based on the LLM's choice. |
| **3. The agent loop** | 40 min | Multi-turn loop: decide → act → observe → decide again. |
| **4. Multi-tool agent** | 35 min | Agent with two tools: `search_documents` + `fetch_webpage`. |
| **5. Exercise** | 25 min | Students add a third tool and observe the agent's behaviour. |
| **6. Wrap-up & preview** | 10 min | What makes agents hard. Preview Session 6: cost, limits, deployment. |

---

## The Core Narrative (Tell This Story)

> *"A RAG system is a very smart lookup. An agent is a very determined intern. The lookup always does the same thing — embed, retrieve, generate. The intern reads the question, decides what to do first, checks their work, and may do several things before giving you an answer."*

The key abstraction: **an agent is an LLM in a loop with the ability to call functions.** The loop continues until the LLM decides it has enough information to answer.

Everything students have built so far — chunking, retrieval, the Streamlit UI — remains intact. Agents are an upgrade to the decision layer, not a replacement of the infrastructure.

Push students to think about when you want an agent versus a plain RAG pipeline. Agents are more powerful but also more expensive (more LLM calls per query) and harder to debug (non-deterministic paths). For simple document Q&A, RAG is almost always the right answer. Agents earn their cost when the task requires **multiple steps or different information sources depending on the question.**

---

## Block-by-Block Instructor Notes

### Block 0 · Framing (15 min)

Draw the two systems side by side:

```
Plain RAG:
  Question → embed → retrieve → generate → Answer
  (always the same path)

Agent:
  Question → [LLM decides] → tool call → observe result
                           → [LLM decides again] → tool call (maybe different tool)
                           → [LLM decides: I have enough] → Answer
  (path varies per question)
```

Ask the class: *"If someone asks 'What did our company's Q3 report say about revenue?' — is that a RAG question or an agent question?"* RAG — one source, one retrieval. Then ask: *"What about 'Compare our Q3 report with the latest industry benchmarks'?"* Agent — it needs the internal doc AND a web source it doesn't know about yet.

**Important grounding:** the agents we build today are simple. Production agent systems (LangGraph, AutoGen, CrewAI) add a lot on top of this. The goal is to understand the underlying primitive so that when students use those frameworks, they're not confused by the magic.

### Block 1 · Tool Calling Basics (30 min)

Groq supports OpenAI-compatible function calling. A "tool" is just a JSON schema that describes a Python function: its name, what it does, and what arguments it takes.

When you include tools in a `chat.completions.create()` call, the model may respond with a `tool_calls` field instead of a text response. That's the model saying: *"I need to call this function before I can answer."*

**Walk through the anatomy of a tool definition carefully:**
```json
{
  "type": "function",
  "function": {
    "name": "search_documents",
    "description": "Search the indexed document collection for relevant chunks",
    "parameters": {
      "type": "object",
      "properties": {
        "query": {
          "type": "string",
          "description": "The search query"
        }
      },
      "required": ["query"]
    }
  }
}
```

The `description` fields are not decorative — the model reads them to decide which tool to call and how. Bad descriptions → wrong tool choices. This is the most common agent bug and worth dwelling on.

**Common student question:** *"Can the model call tools it wasn't given?"* No. It can only call tools you explicitly define. It can, however, call none of them and just answer directly — which is correct behaviour when no tool is needed.

### Block 2 · Tool Dispatch (20 min)

The model tells you which tool to call and with what arguments. You still have to actually call it. That's dispatch: map a tool name to a Python function, parse the arguments from JSON, call the function, get the result.

```python
def dispatch_tool(tool_name: str, tool_args: dict) -> str:
    if tool_name == "search_documents":
        return search_documents(**tool_args)
    elif tool_name == "fetch_webpage":
        return fetch_webpage(**tool_args)
    else:
        return f"Unknown tool: {tool_name}"
```

This is deliberately simple. Students should see that the "agent framework" is just a dictionary lookup at its core. Frameworks like LangChain wrap this with retry logic, streaming, tracing, etc. — but the primitive is just this.

**Important:** after calling the tool, you send the result back to the LLM in a message with `role: "tool"`. The LLM then decides what to do next. This is the turn structure students need to understand:

```
user message → LLM → tool_call message → [you run the tool] → tool result message → LLM → answer
```

### Block 3 · The Agent Loop (40 min)

This is the conceptual heart of the session. The loop runs until `finish_reason == "stop"` (LLM answered) rather than `"tool_calls"` (LLM wants to call another tool).

Build it step by step:

1. Start with a messages list containing just the user question
2. Call the LLM with tools available
3. If `finish_reason == "tool_calls"`: dispatch each tool call, append results to messages, loop again
4. If `finish_reason == "stop"`: return the text response

**Max iterations guard:** always add a `max_iterations` cap. An agent that keeps calling tools without reaching a conclusion will burn through your API quota and your patience. In production systems this is called a "safety rail." For now, 5 iterations is plenty.

**Show the conversation history as it builds.** Print the messages list after each iteration. Students need to see concretely how the agent's "memory" of what it's done accumulates in the messages array.

### Block 4 · Multi-Tool Agent (35 min)

The agent gets two tools:

- `search_documents(query)` — queries the ChromaDB collection from Session 2
- `fetch_webpage(url)` — fetches and cleans a web page (same function from Session 2)

Ask questions that require each tool, and one that requires both. Observe which tool the agent chooses. Then ask a question about something that's in neither source and watch it try (and ideally acknowledge it can't answer).

**Discussion:** *"How does the agent decide which tool to use?"* It reads the tool descriptions and the question. This is why description quality is so important — it's effectively prompting the model on tool selection.

**Do not introduce tool-chaining optimisation, parallel tool calls, or tool result caching here.** Those are important but they belong in a more advanced session. Keep the loop clean and legible.

### Block 5 · Exercise (25 min)

Students add a third tool: `summarise_text(text)` — it takes a long string and returns a concise summary by calling the LLM recursively. Simple implementation:

```python
def summarise_text(text: str) -> str:
    response = groq_client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "user", "content": f"Summarise this in 3 sentences:\n\n{text}"}
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content
```

They define the tool schema, add it to the tools list, add the dispatch case, and test it. The question that triggers it: *"Can you fetch [URL] and give me a summary?"*

This is a good exercise because it makes the loop structure concrete — the agent calls `fetch_webpage`, then decides it needs to summarise the result, calls `summarise_text`, then answers.

### Block 6 · Wrap-up & Preview (10 min)

What makes agents hard in practice:
- Non-determinism — the same question may take different paths on different runs
- Cost — multiple LLM calls per query, each consuming tokens
- Debugging — hard to trace why the agent chose a particular tool path
- Failure modes — the agent can get stuck in loops, call the wrong tool, or give up

Preview Session 6: cost & performance optimisation (caching, token budgets, model selection) and deploying the app to the cloud so it's accessible outside localhost.

---

## Common Misconceptions to Pre-empt

| Misconception | Correction |
|---|---|
| "Agents are smarter than RAG" | They're more flexible, not smarter. More powerful ≠ more appropriate. |
| "The agent executes the tool" | The LLM *requests* the tool call. Your code executes it. The LLM never directly touches your filesystem or APIs. |
| "I need a framework like LangChain to build agents" | No. An agent is an LLM + a loop + functions. The loop you can write in 30 lines of Python. |
| "The agent knows the result of a tool call automatically" | Only if you append it to the messages list as a `tool` role message. Nothing is implicit. |

---

## Dependencies

No new installs needed. Everything from Sessions 2–4 is sufficient.

---

## Assessment Signal

A student has understood this session if they can answer:

1. What does `finish_reason: "tool_calls"` mean, and what should you do when you receive it?
2. Why does the description field in a tool definition matter?
3. What is the message structure after one full tool call cycle? (user → assistant with tool_call → tool result → assistant with answer)
