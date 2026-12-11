"""mini-SWE-agent bridge. Repository edits and commands stay inside sandbox."""
from __future__ import annotations
import os
from common import read_request, emit

def main():
    req=read_request()
    from minisweagent.agents.default import DefaultAgent
    from minisweagent.models import get_model
    from minisweagent.environments.local import LocalEnvironment
    model=os.getenv("MINISWE_MODEL") or os.getenv("NVIDIA_MODEL","meta/llama-3.3-70b-instruct")
    # LiteLLM supports OpenAI-compatible providers; configure model/base/key explicitly.
    model_name=os.getenv("MINISWE_MODEL_NAME", "openai/"+model)
    os.environ["OPENAI_API_KEY"]=os.getenv("NVIDIA_API_KEY") or os.getenv("OPENAI_API_KEY","")
    os.environ["OPENAI_API_BASE"]=os.getenv("NVIDIA_BASE_URL","https://integrate.api.nvidia.com/v1")
    agent=DefaultAgent(get_model(input_model_name=model_name),LocalEnvironment())
    result=agent.run(req["task"])
    emit({"result":str(result)})
if __name__=="__main__":
    try: main()
    except Exception as exc: print(f"mini-SWE-agent bridge error: {exc}",file=__import__("sys").stderr); raise SystemExit(1)
