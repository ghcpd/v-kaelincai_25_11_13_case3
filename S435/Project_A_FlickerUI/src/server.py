from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import asyncio
import json

app = FastAPI()
app.mount('/static', StaticFiles(directory='static'), name='static')
templates = Jinja2Templates(directory='templates')

clients = set()

class ConnectionManager:
    def __init__(self):
        self.active_connections: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_json(self, message: dict):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception as e:
                print('send error', e)

manager = ConnectionManager()

@app.get('/')
async def index(request: Request):
    return templates.TemplateResponse('index.html', {'request': request})

@app.websocket('/ws')
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # echo to all clients
            await manager.send_json(data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# mock control endpoint to emit a scripted sequence
@app.post('/mock/emit')
async def mock_emit(body: dict):
    # body: {events: [...], latency_ms: 30, jitter_ms: 5, drop_rate: 0.0}
    events = body.get('events', [])
    latency = body.get('latency_ms', 0) / 1000.0
    jitter = body.get('jitter_ms', 0) / 1000.0
    drop_rate = body.get('drop_rate', 0.0)

    async def run_sequence():
        import random
        for ev in events:
            # per-event delay
            ev_delay = ev.get('delay', 0)/1000.0
            jitter_val = random.uniform(-jitter, jitter)
            await asyncio.sleep(latency + ev_delay + jitter_val)
            # simple drop simulation
            if random.random() < drop_rate:
                continue
            await manager.send_json(ev)

    asyncio.create_task(run_sequence())
    return {'status': 'ok'}
