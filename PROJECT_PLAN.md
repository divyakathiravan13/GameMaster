# PROJECT PLAN — AI Game Master with Persistent Memory

## Vision

An interactive text-based RPG/adventure game where an LLM acts as the Game Master.
The player interacts using natural language. The system remembers, adapts, and responds
like a living narrative world.

## Core Architecture Principle

```
LLM  ->  proposes
GAME ENGINE  ->  validates
DATABASE  ->  persists
```

The LLM never directly modifies game state or the database.

---

## Development Stages

| Stage | Title | Status |
|-------|-------|--------|
| 0  | Project Scaffolding              | Complete |
| 1  | Basic LLM Game Master Loop       | Complete |
| 2  | Deterministic Game State         | Complete |
| 3  | Persistent Memory                | In Progress |
| 4  | NPC Memory and Relationships     | Pending |
| 5  | Player Behavior Analytics        | Pending |
| 6  | Real ML Player Model             | Pending |
| 7  | Adaptive Storytelling            | Pending |
| 8  | Semantic Memory / Embeddings     | Pending |
| 9  | World Time and Living World      | Pending |
| 10 | Consequences and Living Story    | Pending |
| 11 | AI Lab / Debugging Dashboard     | Pending |
| 12 | AI Evaluation                    | Pending |
| 13 | Save/Load, Error Handling        | Pending |
| 14 | Documentation                    | Pending |

---

## Stage 0 Acceptance Criteria
- Backend starts successfully
- Frontend starts successfully
- Frontend can reach backend (/health)
- SQLite connection works
- No API secrets are hardcoded
- README contains setup instructions
- Project structure is clean

---

## Technology Stack

Backend:    Python 3.11+ / FastAPI / SQLAlchemy / SQLite / Pydantic
LLM:        Anthropic API + Claude / Structured tool-based output
Frontend:   React + Vite / JavaScript / Vanilla CSS
ML:         pandas / numpy / scikit-learn (Stage 6+)
Memory:     SQLite initially -> embeddings later (Stage 8)

---

## Key Design Rules

1. LLM proposes. Engine validates. Database persists.
2. LLM output must be structured (Anthropic tool/structured output).
3. Game engine validates every intent before state changes.
4. Memory is NOT one big text file.
5. Objective event != NPC perception != memory.
6. Not everything should be remembered (importance scoring).
7. Context must be curated (never dump full history to LLM).
8. Machine learning must be real (no fake statistics labeled ML).
9. Debug everything (AI Lab dashboard).
