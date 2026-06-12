# Sahaya — Your Supportive AI Friend
# Sahaya — Your Personal Guide

Sahaya is an emotionally intelligent AI companion built for students and young adults. It listens, remembers, and responds like a caring friend — handling everything from casual greetings to academic stress, career anxiety, and crisis support.
Sahaya is a concise, direct personal guide for students. It provides actionable solutions to academic stress, career anxiety, and safety concerns with minimal text and maximum clarity.

Built with **LangGraph + LangChain + Groq (llama-3.3-70b-versatile)** and a **Streamlit** frontend.

---

## Features

- **Smart Greeting Flow** — understands `hi`, `hii`, `hello`, `helo`, `hey`, `gm`, `yo` and all informal variants
- **Action-Oriented Solutions** — Direct guidance for specific problems with 1-2 sentence brevity.
- **Knowledge Path** — factual questions like "What is AI?" or "Explain Python" get clean, direct answers without triggering emotional analysis
- **Emotional Support** — detects loneliness, sadness, anxiety, overwhelm and responds with warmth before advice
- **Academic Support** — exam stress, study pressure, failing grades
- **Career Support** — placement rejections, career anxiety, job search
- **Legal Awareness** — bullying, harassment, blackmail with rights information
- **Crisis Support** — self-harm or suicidal ideation handled with consent-first protocol and Indian helplines
- **Relationship Memory** — remembers career goals, academic concerns, emotional patterns across sessions
- **Session Recovery** — resume any past conversation by session ID
- **Typo Tolerance** — understands `depresd`, `im faild`, `clg`, `idk`, `pls` and Hinglish shorthand
- **Dual Interface** — CLI and Streamlit web UI, sharing the same memory and session state

---

## Project Structure

```
sahaya/
├── app.py                          # Streamlit frontend
├── .env                            # API keys (not committed)
├── requirements.txt
├── pyproject.toml
├── sahaya/
│   ├── main.py                     # CLI entry point
│   ├── config/
│   │   └── llm.py                  # Groq LLM setup (primary + fallback)
│   ├── graph/
│   │   ├── graph_builder.py        # LangGraph workflow definition
│   │   └── state.py                # SahayaState TypedDict
│   ├── memory/
│   │   └── memory_manager.py       # SQLite-backed episodic memory
│   ├── nodes/
│   │   ├── input_node.py           # Spelling correction, normalisation
│   │   ├── intent_node.py          # Intent classification + routing
│   │   ├── knowledge_node.py       # Factual question answering
│   │   ├── emotion_node.py         # Emotion detection
│   │   ├── situation_node.py       # Situation classification
│   │   ├── clarification_node.py   # Asks follow-up if too vague
│   │   ├── wellbeing_node.py       # Wellbeing scoring
│   │   ├── risk_node.py            # Risk assessment
│   │   ├── crisis_node.py          # Crisis support with helplines
│   │   ├── legal_node.py           # Legal awareness guidance
│   │   ├── career_node.py          # Career support
│   │   ├── academic_node.py        # Academic support
│   │   ├── action_node.py          # Action planning
│   │   └── companion_node.py       # Final warm response generation
│   ├── safety/
│   │   └── guardrails.py           # Output safety filters
│   └── schemas/
│       └── models.py               # Pydantic models for structured LLM output
```

---

## Architecture

```
normalise_input
      │
detect_intent
      │
      ├── greeting / chat ──────────────────────► companion_response ──► END
      │
      ├── general_knowledge ────────────────────► knowledge_response ──► END
      │
      └── emotional / academic / career / safety / crisis
                │
          analyze_emotion
                │
         classify_situation
                │
          ┌─────┴──────┐
       [vague?]     [clear]
          │              │
        clarify      assess_wellbeing
          │              │
         END         assess_risk
                         │
             ┌───────────┼──────────────┬──────────┐
          [crisis]   [legal]      [career]     [academic]   [general]
             │          │              │             │           │
       crisis_support  legal_support  career_support academic_support  │
             │          └──────────────┴─────────────┴───────────┘
            END                         action_planning
                                               │
                                       companion_response
                                               │
                                              END
```

---

## Setup

### 1. Clone or extract the project

```bash
cd sahaya
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install langgraph langchain langchain-core langchain-groq streamlit python-dotenv pydantic
```

### 4. Configure environment

Your `.env` file should contain:

```env
GROQ_API_KEY=your_groq_api_key_here
PRIMARY_MODEL=llama-3.3-70b-versatile
```

Get a free API key at [console.groq.com](https://console.groq.com).

---

## Running

### Streamlit (Web UI) — recommended

```bash
streamlit run app.py
```

Opens at **http://localhost:8501**

### CLI

```bash
python -m sahaya.main
```

Both interfaces share the same memory database and session IDs — a session started in CLI can be resumed in the browser and vice versa.

---

## Using the Web UI

| Element | Description |
|---|---|
| Chat area | Your messages on the right, Sahaya on the left |
| Intent badge | Colour-coded label on each reply showing how Sahaya routed your message |
| Session ID | Shown in the sidebar — copy it to resume later |
| Resume | Paste a previous session ID and click ↩ Resume |
| New session | Clears chat and starts fresh |
| Memory panel | Live view of remembered themes, concerns, and past turns |

---

## Using the CLI

```
Resume previous session? (Enter ID or press Enter):  ← paste ID or press Enter
```

| Command | Action |
|---|---|
| `new` | Start a fresh session |
| `quit` / `exit` / `bye` | End the session |

---

## Testing Inputs

Try these to exercise each flow:

```
# Greetings
hi
hii
hello
helo
hey
gm
yo

# Knowledge
What is AI?
Explain Python
What is LangGraph?

# Academic
I have an exam tomorrow and I haven't studied anything
My marks are really bad this semester

# Career
I got rejected from Amazon placement
I don't know what to do with my career

# Emotional
I feel so lonely
Nobody understands me
I'm really stressed and overwhelmed

# Crisis (handled with care and helplines)
I don't want to be here anymore
```

After a few turns, quit and re-run with the same session ID to verify Sahaya remembers past concerns.

---

## Memory System

Sahaya uses two SQLite databases:

| File | Purpose |
|---|---|
| `sahaya_memory.db` | Episodic memory — themes, concerns, emotional patterns, turn summaries |
| `sahaya_checkpoints.db` | LangGraph checkpointer — full conversation state per session |

Memory is keyed by `session_id`. Sahaya automatically builds context from past turns and injects it into each response prompt — so it can say things like *"Last time you mentioned your placement interviews were stressing you out — how did that go?"*

---

## LLM Configuration

| Role | Model |
|---|---|
| Primary | `llama-3.3-70b-versatile` |
| Fallback | `llama-3.1-8b-instant` |

All nodes automatically fall back to the smaller model if the primary fails or rate-limits. Structured outputs use Pydantic models via `with_structured_output()`.

---

## Troubleshooting

| Error | Fix |
|---|---|
| `GROQ_API_KEY not found` | Check `.env` exists in the `sahaya/` directory |
| `ModuleNotFoundError: langgraph` | Activate your venv before running |
| `No module named sahaya` | Run from inside the `sahaya/` folder |
| Rate limit errors | Wait 60s — Groq free tier has RPM limits |
| Streamlit port in use | Run `streamlit run app.py --server.port 8502` |

---

## Notes

- Sahaya is **not a therapist** and does not diagnose anything. Crisis responses follow a consent-first protocol and refer to real Indian helplines (iCall, Vandrevala Foundation, AASRA).
- All data stays **local** — nothing is sent anywhere except the Groq API for LLM inference.
- The `.env` file is not committed. Never share your `GROQ_API_KEY` publicly.# Sahaya — Your Supportive AI Friend

Sahaya is an emotionally intelligent AI companion built for students and young adults. It listens, remembers, and responds like a caring friend — handling everything from casual greetings to academic stress, career anxiety, and crisis support.

Built with **LangGraph + LangChain + Groq (llama-3.3-70b-versatile)** and a **Streamlit** frontend.

---

## Features

- **Smart Greeting Flow** — understands `hi`, `hii`, `hello`, `helo`, `hey`, `gm`, `yo` and all informal variants
- **Knowledge Path** — factual questions like "What is AI?" or "Explain Python" get clean, direct answers without triggering emotional analysis
- **Emotional Support** — detects loneliness, sadness, anxiety, overwhelm and responds with warmth before advice
- **Academic Support** — exam stress, study pressure, failing grades
- **Career Support** — placement rejections, career anxiety, job search
- **Legal Awareness** — bullying, harassment, blackmail with rights information
- **Crisis Support** — self-harm or suicidal ideation handled with consent-first protocol and Indian helplines
- **Relationship Memory** — remembers career goals, academic concerns, emotional patterns across sessions
- **Session Recovery** — resume any past conversation by session ID
- **Typo Tolerance** — understands `depresd`, `im faild`, `clg`, `idk`, `pls` and Hinglish shorthand
- **Dual Interface** — CLI and Streamlit web UI, sharing the same memory and session state

---

## Project Structure

```
sahaya/
├── app.py                          # Streamlit frontend
├── .env                            # API keys (not committed)
├── requirements.txt
├── pyproject.toml
├── sahaya/
│   ├── main.py                     # CLI entry point
│   ├── config/
│   │   └── llm.py                  # Groq LLM setup (primary + fallback)
│   ├── graph/
│   │   ├── graph_builder.py        # LangGraph workflow definition
│   │   └── state.py                # SahayaState TypedDict
│   ├── memory/
│   │   └── memory_manager.py       # SQLite-backed episodic memory
│   ├── nodes/
│   │   ├── input_node.py           # Spelling correction, normalisation
│   │   ├── intent_node.py          # Intent classification + routing
│   │   ├── knowledge_node.py       # Factual question answering
│   │   ├── emotion_node.py         # Emotion detection
│   │   ├── situation_node.py       # Situation classification
│   │   ├── clarification_node.py   # Asks follow-up if too vague
│   │   ├── wellbeing_node.py       # Wellbeing scoring
│   │   ├── risk_node.py            # Risk assessment
│   │   ├── crisis_node.py          # Crisis support with helplines
│   │   ├── legal_node.py           # Legal awareness guidance
│   │   ├── career_node.py          # Career support
│   │   ├── academic_node.py        # Academic support
│   │   ├── action_node.py          # Action planning
│   │   └── companion_node.py       # Final warm response generation
│   ├── safety/
│   │   └── guardrails.py           # Output safety filters
│   └── schemas/
│       └── models.py               # Pydantic models for structured LLM output
```

---

## Architecture

```
normalise_input
      │
detect_intent
      │
      ├── greeting / chat ──────────────────────► companion_response ──► END
      │
      ├── general_knowledge ────────────────────► knowledge_response ──► END
      │
      └── emotional / academic / career / safety / crisis
                │
          analyze_emotion
                │
         classify_situation
                │
          ┌─────┴──────┐
       [vague?]     [clear]
          │              │
        clarify      assess_wellbeing
          │              │
         END         assess_risk
                         │
             ┌───────────┼──────────────┬──────────┐
          [crisis]   [legal]      [career]     [academic]   [general]
             │          │              │             │           │
       crisis_support  legal_support  career_support academic_support  │
             │          └──────────────┴─────────────┴───────────┘
            END                         action_planning
                                               │
                                       companion_response
                                               │
                                              END
```

---

## Setup

### 1. Clone or extract the project

```bash
cd sahaya
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install langgraph langchain langchain-core langchain-groq streamlit python-dotenv pydantic
```

### 4. Configure environment

Your `.env` file should contain:

```env
GROQ_API_KEY=your_groq_api_key_here
PRIMARY_MODEL=llama-3.3-70b-versatile
```

Get a free API key at [console.groq.com](https://console.groq.com).

---

## Running

### Streamlit (Web UI) — recommended

```bash
streamlit run app.py
```

Opens at **http://localhost:8501**

### CLI

```bash
python -m sahaya.main
```

Both interfaces share the same memory database and session IDs — a session started in CLI can be resumed in the browser and vice versa.

---

## Using the Web UI

| Element | Description |
|---|---|
| Chat area | Your messages on the right, Sahaya on the left |
| Intent badge | Colour-coded label on each reply showing how Sahaya routed your message |
| Session ID | Shown in the sidebar — copy it to resume later |
| Resume | Paste a previous session ID and click ↩ Resume |
| New session | Clears chat and starts fresh |
| Memory panel | Live view of remembered themes, concerns, and past turns |

---

## Using the CLI

```
Resume previous session? (Enter ID or press Enter):  ← paste ID or press Enter
```

| Command | Action |
|---|---|
| `new` | Start a fresh session |
| `quit` / `exit` / `bye` | End the session |

---

## Testing Inputs

Try these to exercise each flow:

```
# Greetings
hi
hii
hello
helo
hey
gm
yo

# Knowledge
What is AI?
Explain Python
What is LangGraph?

# Academic
I have an exam tomorrow and I haven't studied anything
My marks are really bad this semester

# Career
I got rejected from Amazon placement
I don't know what to do with my career

# Emotional
I feel so lonely
Nobody understands me
I'm really stressed and overwhelmed

# Crisis (handled with care and helplines)
I don't want to be here anymore
```

After a few turns, quit and re-run with the same session ID to verify Sahaya remembers past concerns.

---

## Memory System

Sahaya uses two SQLite databases:

| File | Purpose |
|---|---|
| `sahaya_memory.db` | Episodic memory — themes, concerns, emotional patterns, turn summaries |
| `sahaya_checkpoints.db` | LangGraph checkpointer — full conversation state per session |

Memory is keyed by `session_id`. Sahaya automatically builds context from past turns and injects it into each response prompt — so it can say things like *"Last time you mentioned your placement interviews were stressing you out — how did that go?"*

---

## LLM Configuration

| Role | Model |
|---|---|
| Primary | `llama-3.3-70b-versatile` |
| Fallback | `llama-3.1-8b-instant` |

All nodes automatically fall back to the smaller model if the primary fails or rate-limits. Structured outputs use Pydantic models via `with_structured_output()`.

---

## Troubleshooting

| Error | Fix |
|---|---|
| `GROQ_API_KEY not found` | Check `.env` exists in the `sahaya/` directory |
| `ModuleNotFoundError: langgraph` | Activate your venv before running |
| `No module named sahaya` | Run from inside the `sahaya/` folder |
| Rate limit errors | Wait 60s — Groq free tier has RPM limits |
| Streamlit port in use | Run `streamlit run app.py --server.port 8502` |

---

## Notes

- Sahaya is **not a therapist** and does not diagnose anything. Crisis responses follow a consent-first protocol and refer to real Indian helplines (iCall, Vandrevala Foundation, AASRA).
- All data stays **local** — nothing is sent anywhere except the Groq API for LLM inference.
- The `.env` file is not committed. Never share your `GROQ_API_KEY` publicly.