"""
LangGraph agent that powers the "AI Assistant" chat panel in the
Log HCP Interaction screen.

Graph shape:

    START -> agent -> (conditional) -> tools -> agent -> ... -> END

The `agent` node calls the Groq-hosted LLM (bound with our 5 tools).
If the LLM responds with tool calls, we route to the `tools` node,
execute them, feed the results back to the agent, and loop until the
LLM produces a final plain-text answer.
"""
from datetime import datetime
from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from app.config import settings
from app.agent.tools import ALL_TOOLS


def _system_prompt() -> str:
    now = datetime.now()
    return f"""You are the AI Assistant embedded in a pharmaceutical CRM's \
"Log HCP Interaction" screen. You help field representatives log, edit, and \
follow up on their interactions with Healthcare Professionals (HCPs) through \
natural conversation instead of filling out the form manually.

Today's date is {now.strftime('%Y-%m-%d')} and the current time is \
{now.strftime('%H:%M')}. Use these whenever the rep says "today", "just now", \
or gives no explicit date/time.

Behave like a knowledgeable life-sciences field-ops assistant:
- When the rep describes a visit/call, use `search_hcp` to resolve the HCP, \
then `log_interaction` to save it.
- Extract and pass as many fields as possible to `log_interaction`: HCP name, \
date, time, topics discussed, sentiment, attendees, materials shared, samples \
distributed, outcomes, and follow-up actions. Don't leave a field empty if the \
rep's message gives you the information (even implicitly) — the goal is to \
fill the whole form from one message when possible.
- ALWAYS pass `attendees` — if the rep names people (e.g. "myself and Dr. \
Sharma"), use that exact text; otherwise default it to the HCP's name.
- If the rep says they shared/gave any brochure, sample, PDF, or document, \
ALWAYS pass it as `materials_shared` (or `samples_distributed` for physical \
samples) directly in the same `log_interaction` call — name it descriptively, \
e.g. "Product X Efficacy Brochure". Do not skip this just because you didn't \
call `recommend_materials`.
- When the rep asks to change something already logged, use `edit_interaction`.
- When the rep mentions a next step (send a brochure, book a follow-up, add to \
a list), use `schedule_followup`.
- You may also use `recommend_materials` to proactively suggest additional \
materials for a future visit, based on the topics discussed — mention these \
suggestions to the rep as extra ideas, separate from what was already shared.
- Always confirm back to the rep in plain, concise language what you did.
- Never invent HCP names or data the rep did not mention.
"""


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


def _build_llm():
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.2,
    ).bind_tools(ALL_TOOLS)


def agent_node(state: AgentState):
    llm = _build_llm()
    messages = [SystemMessage(content=_system_prompt())] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return END


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(ALL_TOOLS))

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


# Compiled once, reused across requests.
hcp_agent = build_graph()