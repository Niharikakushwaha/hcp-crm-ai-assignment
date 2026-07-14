"""
Tools available to the LangGraph HCP Sales Agent.

Each tool is a thin wrapper around the database layer so the LLM can
read/write CRM data through natural conversation. A fresh SQLAlchemy
session is opened per tool call and closed immediately after, since
tool calls happen outside the normal FastAPI request/response cycle.
"""
import json
from typing import Optional

from langchain_core.tools import tool

from app.database import SessionLocal
from app.models.db_models import HCP, Interaction, FollowUp


def _session():
    return SessionLocal()


@tool
def search_hcp(name: str) -> str:
    """Search for a Healthcare Professional (HCP) by name. If no matching
    HCP is found, a new HCP record is created automatically. Use this
    tool first whenever the rep mentions meeting/discussing with a
    doctor, so you have the hcp_id needed by other tools.
    """
    db = _session()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{name}%")).first()
        if not hcp:
            hcp = HCP(name=name)
            db.add(hcp)
            db.commit()
            db.refresh(hcp)
            return json.dumps({"status": "created", "hcp_id": hcp.id, "name": hcp.name})
        return json.dumps({"status": "found", "hcp_id": hcp.id, "name": hcp.name,
                            "specialty": hcp.specialty, "hospital": hcp.hospital})
    finally:
        db.close()


@tool
def log_interaction(
    hcp_name: str,
    date: str,
    time: str,
    topics_discussed: str,
    interaction_type: str = "Meeting",
    sentiment: str = "Neutral",
    attendees: Optional[str] = None,
    materials_shared: Optional[str] = None,
    samples_distributed: Optional[str] = None,
    outcomes: Optional[str] = None,
    follow_up_actions: Optional[str] = None,
) -> str:
    """Log a new HCP interaction. Extract every field you can from the
    rep's message before calling this tool:
    - hcp_name: who they met
    - date (YYYY-MM-DD) / time (HH:MM): use the current date/time given
      in the system prompt if the rep says "today" or doesn't specify one
    - topics_discussed: what was discussed
    - sentiment: Positive, Neutral, or Negative based on how the HCP reacted
    - attendees: comma-separated names, defaults to the HCP's name if not stated
    - materials_shared / samples_distributed: comma-separated items if any
      brochures/samples were mentioned (e.g. "brochure" -> a brochure name)
    - outcomes: any agreements reached
    - follow_up_actions: any next steps mentioned (also call
      schedule_followup separately for each one)
    Fill in as many of these as the rep's message supports — don't leave
    them empty if the information was stated, even implicitly.
    """
    db = _session()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
        if not hcp:
            hcp = HCP(name=hcp_name)
            db.add(hcp)
            db.commit()
            db.refresh(hcp)

        interaction = Interaction(
            hcp_id=hcp.id,
            interaction_type=interaction_type,
            date=date,
            time=time,
            attendees=attendees or hcp.name,
            topics_discussed=topics_discussed,
            materials_shared=materials_shared,
            samples_distributed=samples_distributed,
            sentiment=sentiment,
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
            source="chat",
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        return json.dumps({
            "status": "logged",
            "interaction_id": interaction.id,
            "hcp_id": hcp.id,
            "hcp_name": hcp.name,
        })
    finally:
        db.close()


@tool
def edit_interaction(
    interaction_id: str,
    field: str,
    new_value: str,
) -> str:
    """Edit a previously logged interaction. `field` must be one of:
    interaction_type, date, time, attendees, topics_discussed,
    materials_shared, samples_distributed, sentiment, outcomes,
    follow_up_actions. `new_value` is the replacement text for that
    field.
    """
    allowed = {
        "interaction_type", "date", "time", "attendees", "topics_discussed",
        "materials_shared", "samples_distributed", "sentiment", "outcomes",
        "follow_up_actions",
    }
    if field not in allowed:
        return json.dumps({"status": "error", "message": f"Field '{field}' is not editable."})

    db = _session()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"status": "error", "message": "Interaction not found."})
        setattr(interaction, field, new_value)
        db.commit()
        return json.dumps({"status": "updated", "interaction_id": interaction_id, "field": field})
    finally:
        db.close()


@tool
def schedule_followup(hcp_name: str, description: str, due_date: Optional[str] = None) -> str:
    """Schedule a follow-up action for an HCP, e.g. a reminder to send a
    brochure, book a follow-up meeting, or add the HCP to an advisory
    board list. `due_date` should be YYYY-MM-DD if known.
    """
    db = _session()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
        followup = FollowUp(
            hcp_id=hcp.id if hcp else None,
            description=description,
            due_date=due_date,
            status="Pending",
        )
        db.add(followup)
        db.commit()
        db.refresh(followup)
        return json.dumps({"status": "scheduled", "followup_id": followup.id, "description": description})
    finally:
        db.close()


@tool
def recommend_materials(topics_discussed: str) -> str:
    """Given the topics discussed with an HCP, recommend relevant
    marketing materials or samples to share on a follow-up visit (e.g.
    a Product X efficacy brochure, a disease-state education leaflet,
    or clinical trial data one-pager). Returns a short list of
    suggestions as JSON.
    """
    suggestions = []
    lowered = topics_discussed.lower()
    catalogue = {
        "efficacy": "Product X Efficacy Data Brochure",
        "safety": "Product X Safety Profile One-Pager",
        "trial": "Latest Clinical Trial Results Summary",
        "dosing": "Dosing & Administration Guide",
        "side effect": "Adverse Event Management Sheet",
        "sample": "Product X Starter Sample Pack",
        "advisory": "Advisory Board Invitation Deck",
    }
    for keyword, material in catalogue.items():
        if keyword in lowered:
            suggestions.append(material)
    if not suggestions:
        suggestions.append("General Product X Overview Brochure")
    return json.dumps({"suggested_materials": suggestions})


ALL_TOOLS = [search_hcp, log_interaction, edit_interaction, schedule_followup, recommend_materials]