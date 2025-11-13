"""
Project A: Pre-Enhancement UI with Flicker Issues
Baseline real-time collaboration interface with unoptimized animations.
Issues: cursor flicker, overlapping indicators, no smooth transitions.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import json
import asyncio
import time
from typing import Dict, List, Set
from dataclasses import dataclass, asdict
from enum import Enum

app = FastAPI()

class EditStatus(str, Enum):
    IDLE = "idle"
    VIEWING = "viewing"
    EDITING = "editing"

@dataclass
class UserState:
    user_id: str
    position: int = 0
    field: str = ""
    status: EditStatus = EditStatus.IDLE
    color: str = "#000000"
    last_update: float = 0.0

class CollaborationManager:
    def __init__(self):
        self.users: Dict[str, UserState] = {}
        self.connections: Dict[str, WebSocket] = {}
        self.colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8"]
        self.color_index = 0
        self.update_count = 0
        
    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        color = self.colors[self.color_index % len(self.colors)]
        self.color_index += 1
        self.users[user_id] = UserState(user_id=user_id, color=color)
        self.connections[user_id] = websocket
        await self.broadcast_state(f"{user_id} joined")
        
    def disconnect(self, user_id: str):
        if user_id in self.connections:
            del self.connections[user_id]
        if user_id in self.users:
            del self.users[user_id]
            
    async def handle_cursor_move(self, user_id: str, position: int, field: str):
        """
        PRE-ENHANCEMENT: No motion interpolation, direct updates causing jitter.
        Each update immediately renders without easing, creating flicker effect.
        """
        if user_id in self.users:
            self.users[user_id].position = position
            self.users[user_id].field = field
            self.users[user_id].last_update = time.time()
            self.update_count += 1
            
            # Intentional: immediate broadcast without batching or throttling
            await self.broadcast_state(f"cursor_move:{user_id}")
            
    async def handle_edit_start(self, user_id: str, field: str):
        """PRE-ENHANCEMENT: No fade-in animation, abrupt visibility changes."""
        if user_id in self.users:
            self.users[user_id].status = EditStatus.EDITING
            self.users[user_id].field = field
            self.update_count += 1
            # Direct broadcast without transition delay
            await self.broadcast_state(f"edit_start:{user_id}")
            
    async def handle_edit_end(self, user_id: str):
        """PRE-ENHANCEMENT: Abrupt status change without fade-out animation."""
        if user_id in self.users:
            self.users[user_id].status = EditStatus.IDLE
            self.users[user_id].position = 0
            self.update_count += 1
            await self.broadcast_state(f"edit_end:{user_id}")
            
    async def broadcast_state(self, event_info: str = ""):
        """PRE-ENHANCEMENT: Sends full state on every update without optimization."""
        state = {
            "timestamp": time.time(),
            "users": [asdict(user) for user in self.users.values()],
            "event": event_info,
            "update_count": self.update_count
        }
        
        disconnected_users = []
        for user_id, connection in self.connections.items():
            try:
                await connection.send_json(state)
            except Exception as e:
                disconnected_users.append(user_id)
                
        for user_id in disconnected_users:
            self.disconnect(user_id)

manager = CollaborationManager()

@app.get("/")
async def get_ui():
    """Serve pre-enhancement UI with flicker issues."""
    return HTMLResponse(HTML_CONTENT_PRE)

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            event_type = data.get("event_type")
            
            if event_type == "cursor_move":
                await manager.handle_cursor_move(
                    user_id,
                    data.get("position", 0),
                    data.get("field", "")
                )
            elif event_type == "edit_start":
                await manager.handle_edit_start(user_id, data.get("field", ""))
            elif event_type == "edit_end":
                await manager.handle_edit_end(user_id)
                
    except WebSocketDisconnect:
        manager.disconnect(user_id)

HTML_CONTENT_PRE = """
<!DOCTYPE html>
<html>
<head>
    <title>Real-Time Collaboration - Project A (Pre-Enhancement)</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f5f5f5;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            padding: 20px;
        }
        
        h1 {
            margin-bottom: 20px;
            color: #333;
        }
        
        .editor-container {
            border: 1px solid #ddd;
            padding: 20px;
            background: #fafafa;
            border-radius: 4px;
            min-height: 300px;
            position: relative;
            overflow: hidden;
        }
        
        .field {
            margin-bottom: 20px;
        }
        
        .field-label {
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
            font-size: 14px;
        }
        
        .field-input {
            width: 100%;
            padding: 12px;
            border: 1px solid #ccc;
            border-radius: 4px;
            font-size: 14px;
            position: relative;
        }
        
        /* PRE-ENHANCEMENT: No cursor animation, direct CSS positioning with flickering */
        .cursor-indicator {
            position: absolute;
            width: 2px;
            height: 20px;
            pointer-events: none;
            /* Missing: transition property causes abrupt jumps */
            /* Missing: animation for fade effects */
        }
        
        .cursor-label {
            position: absolute;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 11px;
            font-weight: bold;
            color: white;
            /* PRE-ENHANCEMENT: No fade animation, visibility toggles abruptly */
            white-space: nowrap;
            pointer-events: none;
        }
        
        /* PRE-ENHANCEMENT: Editing indicator with flickering visibility */
        .editing-status {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 3px;
            font-size: 12px;
            margin-left: 8px;
            /* Missing: smooth opacity transition */
        }
        
        .editing-status.active {
            background: #fff3cd;
            color: #856404;
            border: 1px solid #ffc107;
        }
        
        .user-list {
            margin-top: 20px;
            padding: 15px;
            background: #f9f9f9;
            border-radius: 4px;
            border-left: 4px solid #007bff;
        }
        
        .user-list h3 {
            margin-bottom: 10px;
            font-size: 14px;
        }
        
        .user-item {
            padding: 8px;
            margin-bottom: 8px;
            border-radius: 3px;
            font-size: 13px;
            /* PRE-ENHANCEMENT: No smooth transitions for status changes */
        }
        
        .user-item.editing {
            background: #fff3cd;
            border-left: 3px solid #ffc107;
        }
        
        .user-avatar {
            display: inline-block;
            width: 20px;
            height: 20px;
            border-radius: 50%;
            margin-right: 8px;
            vertical-align: middle;
        }
        
        .controls {
            margin-top: 20px;
            padding: 15px;
            background: #f0f0f0;
            border-radius: 4px;
        }
        
        button {
            padding: 8px 16px;
            margin-right: 10px;
            border: none;
            border-radius: 4px;
            background: #007bff;
            color: white;
            cursor: pointer;
            font-size: 14px;
        }
        
        button:hover {
            background: #0056b3;
        }
        
        .metrics {
            margin-top: 20px;
            padding: 15px;
            background: #e8f4f8;
            border-radius: 4px;
            border-left: 4px solid #17a2b8;
            font-size: 13px;
        }
        
        .metric-row {
            display: flex;
            justify-content: space-between;
            padding: 4px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📋 Real-Time Collaboration - Project A (Pre-Enhancement with Flicker)</h1>
        
        <div class="editor-container">
            <div class="field">
                <div class="field-label">Title</div>
                <input type="text" class="field-input" id="titleField" placeholder="Document title" maxlength="100">
            </div>
            
            <div class="field">
                <div class="field-label">Description</div>
                <textarea class="field-input" id="descField" placeholder="Document description" rows="4" maxlength="500"></textarea>
            </div>
            
            <div class="field">
                <div class="field-label">Content</div>
                <textarea class="field-input" id="contentField" placeholder="Main content" rows="6" maxlength="2000"></textarea>
            </div>
        </div>
        
        <div class="user-list">
            <h3>Active Collaborators</h3>
            <div id="userList"></div>
        </div>
        
        <div class="metrics">
            <div class="metric-row">
                <span>Updates Processed:</span>
                <span id="updateCount">0</span>
            </div>
            <div class="metric-row">
                <span>Connected Users:</span>
                <span id="userCount">0</span>
            </div>
            <div class="metric-row">
                <span>Last Update:</span>
                <span id="lastUpdate">Never</span>
            </div>
        </div>
    </div>
    
    <script>
        const userFields = ['titleField', 'descField', 'contentField'];
        const fieldNames = {'titleField': 'title', 'descField': 'description', 'contentField': 'content'};
        let userId = 'user_' + Math.random().toString(36).substr(2, 9);
        let ws = null;
        let isConnected = false;
        let collaborators = {};
        
        function initWebSocket() {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            ws = new WebSocket(`${protocol}//${window.location.host}/ws/${userId}`);
            
            ws.onopen = function() {
                isConnected = true;
                console.log('Connected:', userId);
            };
            
            ws.onmessage = function(event) {
                const state = JSON.parse(event.data);
                updateCollaborationUI(state);
            };
            
            ws.onerror = function(error) {
                console.error('WebSocket error:', error);
            };
            
            ws.onclose = function() {
                isConnected = false;
                console.log('Disconnected');
                setTimeout(initWebSocket, 3000);
            };
        }
        
        function updateCollaborationUI(state) {
            // PRE-ENHANCEMENT: Renders every update without throttling or optimization
            collaborators = {};
            const userListDiv = document.getElementById('userList');
            userListDiv.innerHTML = '';
            
            for (const user of state.users) {
                collaborators[user.user_id] = user;
                const userItem = document.createElement('div');
                userItem.className = 'user-item' + (user.status === 'editing' ? ' editing' : '');
                userItem.innerHTML = `
                    <span class="user-avatar" style="background: ${user.color}"></span>
                    <span>${user.user_id}</span>
                    <span class="editing-status ${user.status === 'editing' ? 'active' : ''}">
                        ${user.status}
                    </span>
                `;
                userListDiv.appendChild(userItem);
            }
            
            // PRE-ENHANCEMENT: Direct update without animation batching
            document.getElementById('updateCount').textContent = state.update_count || 0;
            document.getElementById('userCount').textContent = state.users.length;
            document.getElementById('lastUpdate').textContent = new Date(state.timestamp * 1000).toLocaleTimeString();
        }
        
        // Setup event listeners
        userFields.forEach(fieldId => {
            const field = document.getElementById(fieldId);
            
            field.addEventListener('focus', function() {
                if (isConnected) {
                    ws.send(JSON.stringify({
                        event_type: 'edit_start',
                        field: fieldNames[fieldId]
                    }));
                }
            });
            
            field.addEventListener('blur', function() {
                if (isConnected) {
                    ws.send(JSON.stringify({
                        event_type: 'edit_end'
                    }));
                }
            });
            
            // PRE-ENHANCEMENT: No throttling or debouncing on input
            field.addEventListener('input', function() {
                if (isConnected) {
                    ws.send(JSON.stringify({
                        event_type: 'cursor_move',
                        position: this.selectionStart || 0,
                        field: fieldNames[fieldId]
                    }));
                }
            });
        });
        
        // Initialize
        initWebSocket();
    </script>
</body>
</html>
"""
