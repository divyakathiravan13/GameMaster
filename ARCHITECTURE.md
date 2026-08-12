# ARCHITECTURE — AI Game Master with Persistent Memory

## System Overview

The system has three layers of responsibility:

```
LLM   ->  PROPOSES  (narrative, intents, memory candidates)
ENGINE -> VALIDATES  (rules, inventory, relationships, world state)
DATABASE -> PERSISTS (all truth; never modified directly by LLM)
```

This separation is the most important architectural decision in the entire project.

---

## Component Map

```
┌─────────────────────────────────────────────┐
│               REACT FRONTEND                │
│  Game UI | Memory Panel | AI Lab Dashboard  │
└────────────────────┬────────────────────────┘
                     │ HTTP (REST/JSON)
┌────────────────────▼────────────────────────┐
│               FASTAPI BACKEND               │
│                                             │
│  ┌──────────────────────────────────────┐   │
│  │         TURN PROCESSOR               │   │
│  │  Orchestrates the full game loop     │   │
│  └────────┬─────────────────────────────┘   │
│           │                                 │
│  ┌────────▼─────────┐  ┌────────────────┐   │
│  │   GAME ENGINE    │  │ MEMORY SYSTEM  │   │
│  │  - rules.py      │  │ - store.py     │   │
│  │  - actions.py    │  │ - retrieval.py │   │
│  │  - game_state.py │  │ - importance.py│   │
│  └────────┬─────────┘  └───────┬────────┘   │
│           │                    │            │
│  ┌────────▼────────────────────▼─────────┐  │
│  │           DATABASE (SQLite)            │  │
│  │  Players | NPCs | Items | Memories     │  │
│  │  Locations | Relationships | Events    │  │
│  └────────────────────────────────────────┘  │
│                                             │
│  ┌──────────────────────────────────────┐   │
│  │         CONTEXT BUILDER              │   │
│  │  Assembles curated prompt context    │   │
│  └────────┬─────────────────────────────┘   │
│           │                                 │
│  ┌────────▼─────────────────────────────┐   │
│  │         LLM CLIENT (Claude)          │   │
│  │  Structured/tool-based output only   │   │
│  │  Never raw JSON hoping               │   │
│  └────────┬─────────────────────────────┘   │
│           │                                 │
│  ┌────────▼─────────────────────────────┐   │
│  │       ML / PLAYER BEHAVIOR           │   │
│  │  features.py | profile.py | model.py │   │
│  └──────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

---

## Data Flow — One Turn

```
1. Player types: "I search the abandoned library."

2. Frontend  →  POST /api/game/action  →  Backend

3. Turn Processor:
   a. Load current game state from DB
   b. Retrieve relevant memories (location, tags, NPCs, recency)
   c. Load NPC state and relationships
   d. Load player behavior profile (Stage 5+)
   e. Build LLM context (curated, never full history)
   f. Call LLM → get structured response

4. LLM returns:
   {
     "narrative": "You find a strange symbol etched into the shelf...",
     "action_type": "exploration",
     "intents": [{"type": "discover_clue", "clue_id": "symbol_001"}],
     "event_tags": ["exploration", "discovery"],
     "memory_candidates": [{"description": "Player found a hidden symbol", "importance": 0.7}]
   }

5. Game Engine validates each intent:
   - Does clue_id "symbol_001" exist at current location? YES → accept
   - Is it already discovered? NO → accept
   - Apply: mark clue discovered, add to player knowledge

6. Memory System:
   - Score importance of the event
   - Create memory if score >= threshold
   - Update short-term memory (last N turns)

7. Response back to Frontend:
   - narrative text
   - updated game state
   - suggested actions
   - (debug: full turn trace)
```

---

## Backend Module Responsibilities

### `engine/`
The deterministic heart of the game. Contains all game rules.
No LLM code here. No randomness that the LLM controls.

- `game_state.py` — The current world snapshot
- `rules.py` — What is and isn't allowed
- `actions.py` — How actions change state
- `turn_processor.py` — Orchestrates a full game turn

### `memory/`
Manages what the system remembers.

- `models.py` — MemoryEvent, NPCMemory schemas
- `store.py` — Writing memories to DB
- `retrieval.py` — Fetching relevant memories
- `importance.py` — Scoring event importance (rule-based first)

### `llm/`
All LLM communication lives here.

- `client.py` — Anthropic API wrapper
- `prompts.py` — System prompt construction
- `schemas.py` — Pydantic schemas for structured output
- `game_master.py` — High-level orchestration of LLM calls

### `ml/`
Player behavior modeling.

- `features.py` — Feature extraction from game events
- `profile.py` — Rule-based behavioral analytics (Stage 5)
- `model.py` — scikit-learn ML model (Stage 6)
- `training.py` — Training pipeline (Stage 6)

### `api/`
FastAPI routes. Thin layer — delegates to engine/memory/llm.

### `db/`
SQLAlchemy setup, ORM models, migration helpers.

---

## LLM Design Decisions

### Why Structured Output?
Free-form: `"The player finds the silver key."` → fragile regex/parsing
Structured: `{"intents": [{"type": "take_item", "item_id": "silver_key"}]}` → reliable

We use Anthropic's tool-calling / structured output feature so the response
always conforms to a Pydantic schema. No hoping.

### Why Not Let LLM Write to DB?
If the LLM hallucinates `"health": 9999`, and we apply it directly,
the game breaks. The engine must check: is the health change valid?
Was there actually a healing item? Are we in a safe zone?
Only then does health change.

### Context Curation
Sending the full game history to Claude every turn would be:
- Expensive (tokens)
- Noisy (irrelevant old events hurt quality)
- Dangerous (context window limits)

Instead, we retrieve only relevant memories using:
- Location match
- NPC match
- Tag match
- Recency
- Importance score
- (Later) Semantic similarity via embeddings

---

## Memory Architecture

```
MEMORY SYSTEM
├── Short-Term Memory    (last N turns, always included)
├── Long-Term Memory     (high-importance events, retrieved by relevance)
├── NPC Memories         (per-NPC perceived events)
├── Objective Events     (what actually happened, ground truth)
└── Player Decisions     (choices the player made)
```

Key distinction:
- OBJECTIVE: "Player took the silver key."
- PLAYER: "I found a key."
- NPC (Arin): "I saw the player steal my key."

These are stored separately because NPCs can have wrong information.

---

## Database Schema (Stage 0 — skeleton)

Tables added incrementally. Stage 0 creates base infrastructure only.
Full schema emerges in Stages 2-4.

---

## Frontend Architecture

Simple React + Vite. No heavy state management.

```
frontend/src/
├── components/
│   ├── GameConsole.jsx       # Main text input/output
│   ├── StatusPanel.jsx       # Player stats
│   ├── SuggestedActions.jsx  # Quick-action buttons
│   └── HealthCheck.jsx       # Connection status (Stage 0)
├── pages/
│   ├── GamePage.jsx          # Main game view
│   └── AiLabPage.jsx         # Debug dashboard (Stage 11)
├── services/
│   └── api.js                # All backend API calls
└── App.jsx
```

---

## Security Notes

- API keys live ONLY in `backend/.env`
- `.env` is in `.gitignore`
- Frontend NEVER sees or transmits API keys
- Debug dashboard never exposes secrets
