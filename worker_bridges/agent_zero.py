"""Agent Zero bridge through its documented external /api_message endpoint."""
from __future__ import annotations
import os, urllib.request, urllib.error, json
from common import read_request, emit

def main():
    req=read_request()
    base=os.environ["AROW_AGENT_ZERO_URL"].rstrip("/")
    key=os.environ["AROW_AGENT_ZERO_API_KEY"]
    payload={"message":req["task"]}
    chat_id=os.getenv("AROW_AGENT_ZERO_CHAT_ID")
    if chat_id: payload["chat_id"]=chat_id
    request=urllib.request.Request(base+"/api_message",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","X-API-KEY":key},method="POST")
    try:
        with urllib.request.urlopen(request,timeout=int(os.getenv("AROW_AGENT_ZERO_TIMEOUT","240"))) as response:
            data=json.loads(response.read().decode())
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Agent Zero API returned HTTP {exc.code}") from exc
    emit(data)
if __name__=="__main__":
    try: main()
    except Exception as exc: print(f"Agent Zero bridge error: {exc}",file=__import__("sys").stderr); raise SystemExit(1)
