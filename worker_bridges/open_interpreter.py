"""Open Interpreter bridge; execution is confined by the outer sandbox."""
from __future__ import annotations
import os, sys
from common import read_request, emit, model_config

def main():
    req=read_request()
    from interpreter import interpreter
    key,base,model=model_config()
    interpreter.llm.model="openai/"+model
    interpreter.llm.api_key=key
    interpreter.llm.api_base=base
    interpreter.auto_run=True
    interpreter.chat(req["task"],display=False,stream=False)
    # Open Interpreter maintains a message history; return the latest assistant output.
    messages=getattr(interpreter,"messages",[])
    text=""
    for message in reversed(messages):
        if message.get("role")=="assistant" and message.get("content"):
            text=str(message["content"]); break
    emit({"response":text or "Task finished; inspect the isolated workspace for artifacts."})
if __name__=="__main__":
    try: main()
    except Exception as exc: print(f"Open Interpreter bridge error: {exc}",file=sys.stderr); raise SystemExit(1)
