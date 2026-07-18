from uuid import uuid4

from fastapi import APIRouter, HTTPException
from langchain_core.messages import AIMessage, HumanMessage
from pydantic import BaseModel, Field

from ai_layer.agent_graph import Graph, State


router = APIRouter()

chat_sessions: dict[str, State] = {}


class AgentChatRequest(BaseModel):
    message: str = Field(min_length=1)
    thread_id: str | None = None


class AgentChatResponse(BaseModel):
    thread_id: str
    answer: str
    action: str | None = None
    retrieved_email_count: int = 0


def create_initial_state() -> State:
    return {
        "emails": None,
        "messages": [],
        "action": None,
        "tool_params": None,
        "final_answer": None,
    }


def get_answer_from_state(state: State) -> str:
    if state.get("final_answer"):
        return str(state["final_answer"])

    for message in reversed(state.get("messages") or []):
        if isinstance(message, AIMessage):
            return str(message.content)

    return "I could not produce an answer for that yet."


@router.post("/chat", response_model=AgentChatResponse)
async def chat_with_agent(req: AgentChatRequest):
    thread_id = req.thread_id or str(uuid4())
    state = chat_sessions.get(thread_id, create_initial_state())

    state["messages"].append(HumanMessage(content=req.message.strip()))

    try:
        result = await Graph.ainvoke(
            state,
            config={"configurable": {"thread_id": thread_id}},
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    retrieved_email_count = len(result.get("emails") or [])
    result["emails"] = None
    chat_sessions[thread_id] = result

    return AgentChatResponse(
        thread_id=thread_id,
        answer=get_answer_from_state(result),
        action=result.get("action"),
        retrieved_email_count=retrieved_email_count,
    )
