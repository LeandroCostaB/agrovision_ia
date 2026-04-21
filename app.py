import os
from fastapi import FastAPI, Request, Response, BackgroundTasks
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from services.config import config
from services.video_monitor import video_monitor
from services.event_repository import event_repo
from services.monitoring_agent import monitoring_agent
from services.schemas import ChatRequest, AgentStatus

app = FastAPI(title="AgroVision AI")

# Montagem de arquivos estáticos
os.makedirs("static/captures", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.on_event("startup")
async def startup_event():
    # Inicia o monitoramento de vídeo em background
    video_monitor.start()

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    events = event_repo.list_events(20)
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "events": events,
        "agent_name": monitoring_agent.profile.name
    })

@app.get("/health")
def health():
    return {"status": "ok", "service": "AgroVision AI"}

@app.get("/camera/status")
def camera_status():
    return {
        "online": video_monitor.online,
        "connected": video_monitor.connected,
        "source": str(config.CAMERA_SOURCE)
    }

@app.get("/events")
def get_events():
    return JSONResponse(content=event_repo.list_events(50))

@app.get("/video_feed")
def video_feed():
    return StreamingResponse(
        video_monitor.generate_mjpeg(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

@app.get("/frame")
def get_frame():
    import cv2
    frame = video_monitor.get_frame()
    if frame is None:
        return JSONResponse(content={"message": "Frame indisponível"}, status_code=503)
    
    _, buffer = cv2.imencode('.jpg', frame)
    return Response(content=buffer.tobytes(), media_type="image/jpeg")

@app.post("/chat")
async def chat(request: ChatRequest):
    response_text = await monitoring_agent.ask(request.question, request.history)
    return {"response": response_text}

@app.get("/agent/status", response_model=AgentStatus)
async def agent_status():
    events = event_repo.list_events(limit=config.AGENT_EVENT_LIMIT)
    preview = monitoring_agent.build_event_context(events)
    
    return {
        "name": monitoring_agent.profile.name,
        "role": monitoring_agent.profile.role,
        "goal": monitoring_agent.profile.goal,
        "events_in_context": len(events),
        "context_preview": preview
    }
