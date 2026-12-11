"""Browser Use bridge. Only use on accounts/sites where automation is authorized."""
from __future__ import annotations
import asyncio, os
from common import read_request, emit, model_config

async def main():
    req=read_request()
    from browser_use import Agent
    from langchain_openai import ChatOpenAI
    key,base,model=model_config()
    llm=ChatOpenAI(model=model,api_key=key,base_url=base)
    agent=Agent(task=req["task"],llm=llm)
    result=await agent.run()
    emit({"result":str(result)})
if __name__=="__main__":
    try: asyncio.run(main())
    except Exception as exc: print(f"Browser Use bridge error: {exc}",file=__import__("sys").stderr); raise SystemExit(1)
