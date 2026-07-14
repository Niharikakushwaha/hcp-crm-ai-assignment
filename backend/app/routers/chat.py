import json

from fastapi import APIRouter, Depends
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import Interaction, HCP
from app.agent.graph import hcp_agent
from app import schemas

router = APIRouter(prefix="/api/chat", tags=["chat"])

# Very small in-memory per-session history. Swap for Redis/DB in production.
_SESSIONS: dict[str, list] = {}


@router.post("", response_model=schemas.ChatResponse)
def chat(payload: schemas.ChatRequest, db: Session = Depends(get_db)):
    history = _SESSIONS.get(payload.session_id, [])
    history.append(HumanMessage(content=payload.message))

    result = hcp_agent.invoke({"messages": history})
    messages = result["messages"]
    _SESSIONS[payload.session_id] = messages

    tool_calls_used = []
    logged_interaction_id = None
    suggested_follow_ups = []

    for msg in messages:
        if isinstance(msg, AIMessage) and getattr(msg, "tool_calls", None):
            for tc in msg.tool_calls:
                tool_calls_used.append(tc["name"])
        if isinstance(msg, ToolMessage):
            try:
                data = json.loads(msg.content)
            except (json.JSONDecodeError, TypeError):
                continue
            if data.get("status") == "logged" and data.get("interaction_id"):
                logged_interaction_id = data["interaction_id"]
            if data.get("suggested_materials"):
                suggested_follow_ups.extend(data["suggested_materials"])

    final_reply = messages[-1].content if messages else ""

    interaction_out = None
    if logged_interaction_id:
        interaction = db.query(Interaction).filter(Interaction.id == logged_interaction_id).first()
        if interaction:
            interaction_out = schemas.InteractionOut.model_validate(interaction)
            hcp = db.query(HCP).filter(HCP.id == interaction.hcp_id).first()
            if hcp:
                interaction_out.hcp_name = hcp.name

    return schemas.ChatResponse(
        reply=final_reply,
        tool_calls=tool_calls_used,
        interaction=interaction_out,
        suggested_follow_ups=suggested_follow_ups,
    )