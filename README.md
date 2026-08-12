# AI Game Master with Persistent Memory

## Overview

An interactive text-based RPG/adventure game where an LLM (Claude) acts as the Game Master.
The player interacts using natural language. The system remembers the player's history and
adapts the experience based on behavior.

**This is NOT a simple chatbot.** The LLM *proposes* — the game engine *validates* — the database *persists*.

---

## Features (Final Vision)

- Natural language player input
- LLM-driven narrative generation (structured output, not free-form)
- Deterministic game engine that validates all proposed state changes
- Persistent memory (short-term, long-term, NPC-specific)
- NPC relationships with objective vs. perceived events
- Player behavior analytics and real ML player modeling
- Adaptive storytelling based on player profile
- Semantic memory retrieval via embeddings
- Living world with time-based NPC schedules
- Cause-and-effect consequence chains
- Full AI Lab / Debug dashboard
- Save / Load / Continue game

---

## Architecture

```
PLAYER
   |
REACT FRONTEND
   |
FASTAPI BACKEND
   |
ACTION / TURN PROCESSOR
   |
GAME ENGINE
  / \
GAME STATE   MEMORY RETRIEVAL
              |
         PLAYER BEHAVIOR MODEL
              |
         CONTEXT BUILDER
              |
         LLM GAME MASTER (Claude)
              |
         STRUCTURED RESPONSE / INTENTS
              |
         GAME ENGINE VALIDATION
              |
         STATE UPDATE + MEMORY UPDATE
              |
         FRONTEND
```

See `ARCHITECTURE.md` for the full design.

---

## Project Structure

```
GameMaster/
├── backend/
│   ├── engine/          # Deterministic game engine
│   ├── memory/          # Memory models, store, retrieval
│   ├── llm/             # Claude client, prompts, schemas
│   ├── ml/              # Player behavior and ML models
│   ├── api/             # FastAPI routes
│   ├── db/              # SQLAlchemy setup and models
│   ├── tests/           # pytest tests
│   └── main.py          # FastAPI app entry point
├── frontend/            # React + Vite frontend
├── .env.example         # Environment variable template
├── .gitignore
├── PROJECT_PLAN.md
├── ARCHITECTURE.md
└── README.md
```

---

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- An [Anthropic API key](https://console.anthropic.com/)

---

### 1. Clone and Navigate

```bash
cd GameMaster
```

---

### 2. Backend Setup

```bash
# Create and activate virtual environment
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp ../.env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Start the backend
uvicorn main:app --reload --port 8000
```

Backend will be available at: http://localhost:8000

Health check: http://localhost:8000/health

API docs: http://localhost:8000/docs

---

### 3. Frontend Setup

```bash
# From project root
cd frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

Frontend will be available at: http://localhost:5173

---

### 4. Verify Everything Works

- Open http://localhost:5173
- The frontend should display a connection status panel
- The status should show "Backend connected" (green)
- Click the "Check Health" button

---

## Environment Variables

Copy `.env.example` to `backend/.env` and fill in:

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | Stage 1+ | Your Anthropic Claude API key |
| `DATABASE_URL` | No | SQLite path (default: `./gamemaster.db`) |
| `DEBUG` | No | Enable debug logging (`true`/`false`) |
| `ENVIRONMENT` | No | `development` or `production` |

**Never commit your `.env` file. It is in `.gitignore`.**

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## Development Progress

See [PROJECT_PLAN.md](./PROJECT_PLAN.md) for the full stage-by-stage plan.

**Current Stage: 0 — Project Scaffolding**

---

## Learning Goals

This project is designed to teach:
- LLMs and structured/tool-based output
- AI agents and orchestration
- Persistent AI memory
- Game state management
- NPC memory and relationships
- Player behavior modeling
- Adaptive storytelling
- Embeddings and semantic memory
- AI evaluation
- Full-stack AI application architecture

See `AI_LEARNING_NOTES.md` (created in later stages) for deep dives.

---

## Known Limitations (Stage 0)

- No LLM integration yet (Stage 1)
- No game state (Stage 2)
- No memory (Stage 3)
- Frontend is a skeleton

---

## License

Personal learning project. Not for commercial use.
