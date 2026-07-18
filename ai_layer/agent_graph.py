from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from typing import TypedDict, Optional, Literal, Annotated
from db.db_read import read_from_emails, read_from_interviews
from ai_layer.agents import mailion_agent
from langchain.messages import AnyMessage
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolCall, ToolMessage
from langgraph.types import Command
import asyncio
import json


memory = InMemorySaver()

class State (TypedDict):
    emails: Optional[list]
    messages: Annotated[list[AnyMessage], add_messages]
    action: Optional[Literal["tool_call", "final_answer"]]
    tool_params: Optional[dict]
    final_answer: Optional[str]

def call_read_from_emails_tool(state: State):
    
    result = read_from_emails(**state["tool_params"])
    return {"emails": result}

def call_read_from_interviews_tool(state: State):
    
    result = read_from_interviews(**state["tool_params"])
    return {"emails": result}


def router(state: State):
    if state["action"] == "tool_call":
        return "tool_node"
    else:
        return END



def tool_router(state: State):
   # tool_name = state["tool_params"].get("tool_name")
    
    tool_params = dict(state["tool_params"] or {})
    tool_name = tool_params.pop("tool_name", None)
    
    if tool_name == "read_from_emails":
       # result = read_from_emails(**state["tool_params"])
        result = read_from_emails(**tool_params)
        return {"emails": result}
    
    if tool_name == "read_from_interviews":
        #result = read_from_interviews(**state["tool_params"])
        result = read_from_interviews(**tool_params)
        return {"emails": result}

    if state["tool_params"] is None:
        return END
    
    



def print_messages(messages: list[AnyMessage]):
    print("messages:")
    for index, message in enumerate(messages, start=1):
        role = getattr(message, "type", message.__class__.__name__)
        content = getattr(message, "content", message)
        print(f"{index}. {role}: {content}")


async def call_mailion_agent(state: State):
    
    if state["emails"] is None:
        result = await mailion_agent(messages=state["messages"])
        
    elif state["emails"] is not None:
        result = await mailion_agent(emails=state["emails"], messages=state["messages"])
        
    parsed = json.loads(result)
    
    
    updates = {
        "action": parsed["action"],
        "tool_params": parsed.get("tool_params"),
        "final_answer": parsed.get("answer"),
    }
    
    if parsed["action"] == "final_answer" and parsed.get("answer") is not None:
        updates["messages"] = [AIMessage(content=parsed["answer"])]

    return updates



builder = StateGraph(State)
builder.add_node("call_mailion_agent",call_mailion_agent)
builder.add_node("tool_node", tool_router)

builder.add_edge(START, "call_mailion_agent")
builder.add_conditional_edges(
    "call_mailion_agent",
    router,
    {
        "tool_node": "tool_node",
        END: END,
    }
)
builder.add_edge("tool_node", "call_mailion_agent")

Graph =  builder.compile(checkpointer=memory)



if __name__ == "__main__":
    async def main():
        initial_state = {
            "emails": None,
            "messages": [],
            "action": None,
            "tool_params": None,
            "final_answer": None
        }

        config = {"configurable": {"thread_id": "user-1"}}
    

        while True:
            humanmessage = input("User: ")
            initial_state["messages"].append(HumanMessage(content=humanmessage))

            result = await Graph.ainvoke(initial_state, config=config)
       #    if result["final_answer"] is not None:
       #        initial_state["messages"].append(AIMessage(content=result["final_answer"])) #result["final_answer"])
       #    if result["tool_params"] is not None:
       #        initial_state["messages"].append(result["tool_params"])

            initial_state = result
            print("==============================================================")
            print("taken actions : \n", initial_state["action"])
            print("==============================================================")
            print("retrieved emails : \n", initial_state["emails"])
            print("==============================================================")
            print_messages(initial_state["messages"])

            initial_state["emails"] = None # Clear emails from state to avoid passing them again to the agent in the next iteration


    asyncio.run(main())
