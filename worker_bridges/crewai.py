"""CrewAI single-task crew bridge using the configured OpenAI-compatible model."""
from __future__ import annotations
import os
from common import read_request, emit, model_config

def main():
    req=read_request()
    from crewai import Agent, Task, Crew, Process, LLM
    key,base,model=model_config()
    llm=LLM(model="openai/"+model,api_key=key,base_url=base)
    agent=Agent(role="Task specialist",goal="Complete the assigned task accurately and report verifiable results.",backstory="You are a specialist agent operating inside Arow's isolated worker environment.",llm=llm,verbose=False)
    task=Task(description=req["task"],expected_output="A concise report of work completed, decisions, and any artifacts created.",agent=agent)
    result=Crew(agents=[agent],tasks=[task],process=Process.sequential,verbose=False).kickoff()
    emit({"result":str(result)})
if __name__=="__main__":
    try: main()
    except Exception as exc: print(f"CrewAI bridge error: {exc}",file=__import__("sys").stderr); raise SystemExit(1)
