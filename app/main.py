import json, uuid
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field
from app.agent import graph

app = FastAPI()
class Ticket(BaseModel):
    text: str = Field(min_length=5, max_length=4000)

def cfg(tid): return {"configurable": {"thread_id": tid}}

@app.get("/")
def home(): return FileResponse("app/index.html")

@app.post("/tickets")
def triage(t: Ticket):
    tid = uuid.uuid4().hex
    def events():
        yield f"data: {json.dumps({'id': tid})}\n\n"
        try:
            for step in graph.stream({"ticket": t.text}, cfg(tid), stream_mode="updates"):
                if "__interrupt__" not in step:
                    yield f"data: {json.dumps(step)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'failed': type(e).__name__})}\n\n"
        yield f"data: {json.dumps({'awaiting_approval': 'create_issue' in graph.get_state(cfg(tid)).next})}\n\n"
    return StreamingResponse(events(), media_type="text/event-stream")

@app.post("/tickets/{tid}/approve")
def approve(tid: str):
    if "create_issue" not in graph.get_state(cfg(tid)).next:
        raise HTTPException(409, "Nothing awaiting approval")
    return {"issue": graph.invoke(None, cfg(tid))["issue"]}
