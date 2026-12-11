"""OpenHands SDK bridge; run only in a disposable, restricted workspace."""
from __future__ import annotations
import os, asyncio
from common import read_request, emit, model_config

async def main():
    req=read_request()
    from openhands.sdk import LLM, Agent, Conversation, Tool
    from openhands.tools.execute_bash import TerminalTool
    from openhands.tools.file_editor import FileEditorTool
    from openhands.tools.task_tracker import TaskTrackerTool
    key,base,model=model_config()
    llm=LLM(model=os.getenv("OPENHANDS_MODEL",model),api_key=key,base_url=base)
    agent=Agent(llm=llm,tools=[Tool(name=TerminalTool.name),Tool(name=FileEditorTool.name),Tool(name=TaskTrackerTool.name)])
    conversation=Conversation(agent=agent,workspace=os.getcwd())
    conversation.send_message(req["task"])
    result=conversation.run()
    emit({"result":str(result) if result is not None else "Conversation completed"})
if __name__=="__main__":
    try: asyncio.run(main())
    except Exception as exc: print(f"OpenHands bridge error: {exc}",file=__import__("sys").stderr); raise SystemExit(1)
