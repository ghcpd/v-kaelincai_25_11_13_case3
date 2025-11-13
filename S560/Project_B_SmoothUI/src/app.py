from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
import json
import asyncio

app = FastAPI()
app.mount('/static', StaticFiles(directory='./static'), name='static')
templates = Jinja2Templates(directory='./templates')

clients = set()

@app.get('/')
async def index(request: Request):
    return templates.TemplateResponse('index.html', { 'request': request })

@app.websocket('/ws')
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            data = await ws.receive_text()
            msg = json.loads(data)
            # broadcast
            for c in list(clients):
                try:
                    await c.send_text(json.dumps(msg))
                except Exception:
                    pass
    except WebSocketDisconnect:
        clients.remove(ws)

@app.post('/broadcast')
async def broadcast(payload: dict):
    for evt in payload.get('events', []):
        await asyncio.sleep((evt.get('delay', payload.get('delay_ms', 20)))/1000.0)
        if evt.get('drop', False):
            continue
        for c in list(clients):
            try:
                await c.send_text(json.dumps(evt))
            except Exception as ex:
                # ignore send errors for tests
                pass
    return {'status': 'ok'}

@app.get('/health')
async def health():
    return {'status': 'ok'}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8002)
