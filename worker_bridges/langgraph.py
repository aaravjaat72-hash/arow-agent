"""LangGraph stateful single-node agent bridge."""
from __future__ import annotations
import os
from typing import TypedDict
from common import read_request, emit, model_config

class State(TypedDict):
    task: str
    result: str

def main():
    req=read_request()
    from langgraph.graph import StateGraph, START, END
    from langchain_openai import ChatOpenAI
    key,base,model=model_config()
    llm=ChatOpenAI(model=model,api_key=key,base_url=base)
    def execute(state: State) -> State:
        answer=llm.invoke(state["task"])
        return {"task":state["task"],"result":str(answer.content)}
    graph=StateGraph(State)
    graph.add_node("agent",execute)
    graph.add_edge(START,"agent")
    graph.add_edge("agent",END)
    result=graph.compile().invoke({"task":req["task"],"result":""})
    emit({"result":result["result"]})
if __name__=="__main__":
    try: main()
    except Exception as exc: print(f"LangGraph bridge error: {exc}",file=__import__("sys").stderr); raise SystemExit(1)
