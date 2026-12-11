"""Microsoft Agent Framework bridge using its OpenAI-compatible chat client."""
from __future__ import annotations
import asyncio, os
from common import read_request, emit, model_config

async def main():
    req=read_request()
    from agent_framework import Agent
    from agent_framework.openai import OpenAIChatCompletionClient
    key,base,model=model_config()
    client=OpenAIChatCompletionClient(model=model,api_key=key,base_url=base)
    agent=Agent(client=client,name="Arow Multi-runtime Worker",instructions="Complete the assigned task. Do not claim external actions unless confirmed.")
    result=await agent.run(req["task"])
    emit({"result":getattr(result,"text",str(result))})
if __name__=="__main__":
    try: asyncio.run(main())
    except Exception as exc: print(f"Microsoft Agent Framework bridge error: {exc}",file=__import__("sys").stderr); raise SystemExit(1)
