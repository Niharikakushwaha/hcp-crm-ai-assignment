# AI-First CRM — HCP Module: Log Interaction Screen

An AI-first Customer Relationship Management module for pharmaceutical field
representatives, built for the **Log Interaction Screen**. Reps can log a
Healthcare Professional (HCP) interaction either through a **structured
form** or a **conversational AI chat interface**, powered by a
**LangGraph** agent running on **Groq**.

## What this is

- **Frontend**: React + Redux Toolkit UI with a two-panel layout — the
  structured interaction form on the left, and an AI Assistant chat panel
  on the right (mirrors the reference design/video provided in the
  assignment).
- **Backend**: Python + FastAPI, exposing REST endpoints for interactions
  and HCPs, plus a `/api/chat` endpoint that drives the LangGraph agent.
- **AI Agent**: A LangGraph `StateGraph` (agent node ↔ tool node loop)
  bound to 5 tools, using Groq's `gemma2-9b-it` model (fallback:
  `llama-3.3-70b-versatile`).
- **Database**: SQLAlchemy models, works with Postgres or MySQL (defaults
  to local SQLite for zero-config local runs — swap `DATABASE_URL` in
  `.env` to point at Postgres/MySQL).

## LangGraph Agent

**Role of the agent:** the agent sits behind the "AI Assistant" chat panel
and acts as the rep's conversational interface into the CRM. Instead of
manually filling every form field, a rep can type something like *"Met Dr.
Sharma today, discussed Product X efficacy data, she was positive, I
promised to send the Phase III PDF and add her to the advisory board
invite list"* — the agent parses this, resolves the HCP, saves a
structured interaction record, and schedules the mentioned follow-ups,
all through natural conversation.

The graph is a minimal ReAct-style loop:

```
START -> agent (LLM + bound tools) -> conditional edge
              ├── tool_calls present -> tools node -> back to agent
              └── no tool_calls      -> END
```

### The 5 tools

| Tool | Purpose |
|---|---|
| `search_hcp` | Looks up an HCP by name (creates one if it doesn't exist yet), so other tools have a resolved `hcp_id`. |
| `log_interaction` | **Captures interaction data.** Takes the rep's free-text notes (already summarized/entity-extracted by the LLM into topics, sentiment, etc.) and writes a new structured `Interaction` row. |
| `edit_interaction` | **Modifies logged data.** Lets the rep say "actually change the sentiment to Positive" and updates the specific field on an existing interaction. |
| `schedule_followup` | Creates a follow-up task (e.g. "send Phase III PDF next week", "add Dr. Sharma to advisory board list"). |
| `recommend_materials` | Suggests relevant brochures/samples to bring on the next visit, based on keywords in the discussed topics — mirrors the "AI Suggested Follow-ups" panel in the reference design. |

See `backend/app/agent/tools.py` for implementations and
`backend/app/agent/graph.py` for the graph wiring.

## Project structure

```
hcp-crm/
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   ├── tools.py       # 5 LangGraph tools
│   │   │   └── graph.py       # StateGraph agent definition
│   │   ├── models/db_models.py# SQLAlchemy models (HCP, Interaction, FollowUp)
│   │   ├── routers/           # interactions, hcps, chat endpoints
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── database.py
│   │   ├── config.py
│   │   └── main.py            # FastAPI app entrypoint
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── LogInteractionForm.jsx   # structured form panel
    │   │   └── AIAssistantChat.jsx      # chat panel
    │   ├── store/
    │   │   ├── slices/interactionSlice.js
    │   │   ├── slices/chatSlice.js
    │   │   └── store.js
    │   ├── api/client.js
    │   └── App.jsx / main.jsx
    ├── index.html
    ├── vite.config.js
    └── package.json
```

## Running locally

### 1. Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edit .env and add your GROQ_API_KEY (get one free at https://console.groq.com/keys)
# DATABASE_URL defaults to SQLite; point it at Postgres/MySQL if you prefer

uvicorn app.main:app --reload --port 8000
```

The API is now live at `http://localhost:8000` (docs at
`http://localhost:8000/docs`).

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` calls to the backend on
port 8000.

## How the two logging paths work

- **Structured form** (left panel): fill in HCP, date/time, topics,
  materials/samples, sentiment, outcomes, follow-ups → `POST
  /api/interactions` saves it directly.
- **Conversational chat** (right panel, "AI Assistant"): free-text message
  → `POST /api/chat` → LangGraph agent resolves HCP, calls
  `log_interaction`/`edit_interaction`/`schedule_followup`/
  `recommend_materials` as needed → the logged interaction is streamed
  back and merged into the form fields on the left, and suggested
  materials appear under "AI Suggested Follow-ups".

## Notes

- `DATABASE_URL` supports Postgres (`postgresql+psycopg2://...`) and MySQL
  (`mysql+pymysql://...`); SQLite is the local zero-config default.
- Chat history is kept in-memory per `session_id` for simplicity — swap
  `_SESSIONS` in `app/routers/chat.py` for Redis/DB storage in production.
- Google Inter is loaded via Google Fonts in `index.html` and set as the
  base font in `styles/global.css`.
