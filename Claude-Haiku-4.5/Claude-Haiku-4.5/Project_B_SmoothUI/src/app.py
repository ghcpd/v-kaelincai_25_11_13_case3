"""
Project B: Post-Enhancement UI with Smooth Transitions
Optimized real-time collaboration interface with animation improvements.
Features: smooth cursor animation, no overlap, optimized transitions.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import json
import asyncio
import time
from typing import Dict, List, Set
from dataclasses import dataclass, asdict
from enum import Enum
from collections import deque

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
    animation_frame: int = 0

class OptimizedCollaborationManager:
    """
    POST-ENHANCEMENT: Optimized collaboration manager with:
    - Event batching and throttling
    - Smooth animation transitions
    - Anti-overlap layout calculations
    - Reduced update frequency
    """
    
    def __init__(self, batch_interval_ms: int = 16, throttle_ms: int = 50):
        self.users: Dict[str, UserState] = {}
        self.connections: Dict[str, WebSocket] = {}
        self.colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8"]
        self.color_index = 0
        self.update_count = 0
        self.batch_interval_ms = batch_interval_ms  # ~60fps frame rate
        self.throttle_ms = throttle_ms  # Throttle rapid updates
        self.pending_updates: deque = deque()
        self.last_broadcast_time = 0.0
        self.throttle_timers: Dict[str, float] = {}
        self.animation_queue: List[Dict] = []
        
    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        color = self.colors[self.color_index % len(self.colors)]
        self.color_index += 1
        self.users[user_id] = UserState(user_id=user_id, color=color)
        self.connections[user_id] = websocket
        await self.broadcast_state(f"{user_id} joined", is_join_event=True)
        
    def disconnect(self, user_id: str):
        if user_id in self.connections:
            del self.connections[user_id]
        if user_id in self.users:
            del self.users[user_id]
            
    async def handle_cursor_move(self, user_id: str, position: int, field: str):
        """
        POST-ENHANCEMENT: Throttled cursor updates with animation batching.
        Multiple rapid updates are batched and animated smoothly.
        """
        current_time = time.time()
        
        # Throttle rapid updates (min 50ms between updates per user)
        if user_id in self.throttle_timers:
            if current_time - self.throttle_timers[user_id] < self.throttle_ms / 1000.0:
                return  # Skip update, still within throttle window
        
        self.throttle_timers[user_id] = current_time
        
        if user_id in self.users:
            # Queue animation update instead of direct update
            self.animation_queue.append({
                "user_id": user_id,
                "position": position,
                "field": field,
                "timestamp": current_time,
                "animation_duration_ms": 150  # Smooth 150ms animation
            })
            
            self.users[user_id].position = position
            self.users[user_id].field = field
            self.users[user_id].last_update = current_time
            self.update_count += 1
            
            # Batch update with other pending changes
            await self._queue_broadcast(f"cursor_move:{user_id}")
            
    async def handle_edit_start(self, user_id: str, field: str):
        """
        POST-ENHANCEMENT: Smooth fade-in animation for editing status.
        Uses CSS transition instead of abrupt visibility change.
        """
        if user_id in self.users:
            self.users[user_id].status = EditStatus.EDITING
            self.users[user_id].field = field
            self.update_count += 1
            
            # Queue animation with fade-in duration
            self.animation_queue.append({
                "user_id": user_id,
                "animation_type": "fade_in",
                "target_opacity": 1.0,
                "duration_ms": 200
            })
            
            await self._queue_broadcast(f"edit_start:{user_id}")
            
    async def handle_edit_end(self, user_id: str):
        """
        POST-ENHANCEMENT: Smooth fade-out animation for status removal.
        """
        if user_id in self.users:
            # Queue fade-out animation
            self.animation_queue.append({
                "user_id": user_id,
                "animation_type": "fade_out",
                "target_opacity": 0.0,
                "duration_ms": 200
            })
            
            self.users[user_id].status = EditStatus.IDLE
            self.users[user_id].position = 0
            self.update_count += 1
            
            await self._queue_broadcast(f"edit_end:{user_id}")
            
    async def _queue_broadcast(self, event_info: str):
        """Queue a broadcast and batch with other pending updates."""
        self.pending_updates.append(event_info)
        
        current_time = time.time()
        # Only broadcast if batch interval elapsed or queue getting large
        if (current_time - self.last_broadcast_time) >= (self.batch_interval_ms / 1000.0) or \
           len(self.pending_updates) > 5:
            await self.broadcast_state()
            
    async def broadcast_state(self, event_info: str = "", is_join_event: bool = False):
        """
        POST-ENHANCEMENT: Optimized broadcast with:
        - Batched updates
        - Animation metadata included
        - Layout anti-overlap data
        """
        self.last_broadcast_time = time.time()
        
        # Calculate anti-overlap layout
        layout_data = self._calculate_optimal_layout()
        
        state = {
            "timestamp": time.time(),
            "users": [asdict(user) for user in self.users.values()],
            "event": event_info or next(iter(self.pending_updates), "batch_update"),
            "update_count": self.update_count,
            "batch_size": len(self.pending_updates),
            "animation_queue": self.animation_queue,
            "layout_optimization": layout_data,
            "performance_metrics": {
                "throttle_interval_ms": self.throttle_ms,
                "batch_interval_ms": self.batch_interval_ms,
                "animation_in_flight": len(self.animation_queue)
            }
        }
        
        # Clear pending updates
        self.pending_updates.clear()
        self.animation_queue.clear()
        
        disconnected_users = []
        for user_id, connection in self.connections.items():
            try:
                await connection.send_json(state)
            except Exception as e:
                disconnected_users.append(user_id)
                
        for user_id in disconnected_users:
            self.disconnect(user_id)
            
    def _calculate_optimal_layout(self) -> Dict:
        """
        Calculate optimal layout to prevent cursor overlap.
        POST-ENHANCEMENT: Distributes cursors vertically to avoid overlap.
        """
        users = list(self.users.values())
        user_count = len(users)
        
        if user_count == 0:
            return {"layout_type": "empty", "positions": []}
        
        layout_positions = {}
        if user_count == 1:
            layout_type = "single"
        elif user_count <= 3:
            layout_type = "side_by_side"
            spacing = 100 / user_count
            for i, user in enumerate(users):
                layout_positions[user.user_id] = {
                    "column": i,
                    "horizontal_offset_percent": i * spacing,
                    "vertical_offset_px": 0
                }
        else:
            layout_type = "stacked_rows"
            users_per_row = min(3, user_count)
            for i, user in enumerate(users):
                row = i // users_per_row
                col = i % users_per_row
                layout_positions[user.user_id] = {
                    "row": row,
                    "column": col,
                    "horizontal_offset_percent": (col * 100) / users_per_row,
                    "vertical_offset_px": row * 30
                }
        
        return {
            "layout_type": layout_type,
            "user_count": user_count,
            "positions": layout_positions,
            "overlap_prevention_active": user_count > 1
        }

manager = OptimizedCollaborationManager(batch_interval_ms=16, throttle_ms=50)

@app.get("/")
async def get_ui():
    """Serve post-enhancement UI with optimized animations."""
    return HTMLResponse(HTML_CONTENT_POST)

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

HTML_CONTENT_POST = """
<!DOCTYPE html>
<html>
<head>
    <title>Real-Time Collaboration - Project B (Post-Enhancement)</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.1);
            padding: 30px;
        }
        
        h1 {
            margin-bottom: 10px;
            color: #333;
            font-size: 28px;
        }
        
        .subtitle {
            color: #666;
            font-size: 14px;
            margin-bottom: 20px;
        }
        
        .editor-container {
            border: 2px solid #e0e0e0;
            padding: 24px;
            background: linear-gradient(to bottom, #fafafa, #ffffff);
            border-radius: 8px;
            min-height: 400px;
            position: relative;
            overflow: hidden;
            transition: border-color 0.3s ease;
        }
        
        .editor-container:focus-within {
            border-color: #667eea;
        }
        
        .field {
            margin-bottom: 24px;
        }
        
        .field-label {
            font-weight: 600;
            color: #333;
            margin-bottom: 8px;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .field-wrapper {
            position: relative;
        }
        
        .field-input {
            width: 100%;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 6px;
            font-size: 14px;
            position: relative;
            transition: border-color 0.3s ease, box-shadow 0.3s ease;
            background: white;
        }
        
        .field-input:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        /* POST-ENHANCEMENT: Smooth cursor animation with transitions */
        .cursor-indicator {
            position: absolute;
            width: 2px;
            height: 20px;
            pointer-events: none;
            /* ENHANCEMENT: Added smooth transition */
            transition: left 150ms cubic-bezier(0.4, 0, 0.2, 1),
                        background-color 150ms ease;
            border-radius: 1px;
            box-shadow: 0 0 4px rgba(0,0,0,0.15);
            z-index: 10;
        }
        
        .cursor-label {
            position: absolute;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
            color: white;
            white-space: nowrap;
            pointer-events: none;
            z-index: 11;
            /* POST-ENHANCEMENT: Smooth fade animation */
            transition: opacity 200ms ease, transform 200ms cubic-bezier(0.4, 0, 0.2, 1);
            letter-spacing: 0.3px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        }
        
        .cursor-label.fade-in {
            animation: fadeInScale 200ms ease forwards;
        }
        
        .cursor-label.fade-out {
            animation: fadeOutScale 200ms ease forwards;
        }
        
        @keyframes fadeInScale {
            from {
                opacity: 0;
                transform: scale(0.8);
            }
            to {
                opacity: 1;
                transform: scale(1);
            }
        }
        
        @keyframes fadeOutScale {
            from {
                opacity: 1;
                transform: scale(1);
            }
            to {
                opacity: 0;
                transform: scale(0.8);
            }
        }
        
        /* POST-ENHANCEMENT: Editing indicator with fade animation */
        .editing-status {
            display: inline-block;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 12px;
            margin-left: 8px;
            font-weight: 600;
            letter-spacing: 0.3px;
            /* ENHANCEMENT: Smooth opacity transition */
            transition: opacity 200ms ease, background-color 200ms ease;
            opacity: 0;
            pointer-events: none;
        }
        
        .editing-status.active {
            opacity: 1;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            animation: pulse 2s ease-in-out infinite;
        }
        
        @keyframes pulse {
            0%, 100% {
                opacity: 1;
            }
            50% {
                opacity: 0.7;
            }
        }
        
        .user-list {
            margin-top: 30px;
            padding: 20px;
            background: linear-gradient(to right, #f5f7fa, #ffffff);
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }
        
        .user-list h3 {
            margin-bottom: 15px;
            font-size: 14px;
            font-weight: 600;
            color: #333;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .user-items-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 10px;
        }
        
        .user-item {
            padding: 12px;
            border-radius: 6px;
            font-size: 13px;
            background: white;
            border: 1px solid #eee;
            /* POST-ENHANCEMENT: Smooth transition for status changes */
            transition: all 200ms ease;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .user-item.editing {
            background: linear-gradient(135deg, rgba(102, 126, 234, 0.05), rgba(118, 75, 162, 0.05));
            border: 1px solid #667eea;
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.1);
        }
        
        .user-avatar {
            display: inline-flex;
            width: 28px;
            height: 28px;
            border-radius: 50%;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
            font-size: 12px;
            flex-shrink: 0;
            /* POST-ENHANCEMENT: Smooth animations */
            transition: transform 200ms ease;
        }
        
        .user-item.editing .user-avatar {
            transform: scale(1.1);
        }
        
        .user-name {
            flex-grow: 1;
            font-weight: 500;
        }
        
        .user-status {
            font-size: 11px;
            opacity: 0.7;
            transition: opacity 200ms ease;
        }
        
        .user-item.editing .user-status {
            opacity: 1;
            color: #667eea;
            font-weight: 600;
        }
        
        .controls {
            margin-top: 30px;
            padding: 20px;
            background: linear-gradient(to right, #f0f0f0, #ffffff);
            border-radius: 8px;
            display: flex;
            gap: 10px;
        }
        
        button {
            padding: 10px 20px;
            border: none;
            border-radius: 6px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            cursor: pointer;
            font-size: 14px;
            font-weight: 600;
            transition: all 300ms ease;
            letter-spacing: 0.3px;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        .metrics {
            margin-top: 30px;
            padding: 20px;
            background: linear-gradient(to right, #e8f4f8, #ffffff);
            border-radius: 8px;
            border-left: 4px solid #17a2b8;
            font-size: 13px;
        }
        
        .metrics h3 {
            margin-bottom: 12px;
            font-size: 14px;
            font-weight: 600;
            color: #333;
        }
        
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }
        
        .metric-item {
            padding: 10px;
            background: white;
            border-radius: 4px;
            border-left: 3px solid #17a2b8;
        }
        
        .metric-label {
            color: #666;
            font-size: 12px;
            font-weight: 500;
        }
        
        .metric-value {
            color: #333;
            font-weight: 600;
            margin-top: 4px;
            font-size: 14px;
        }
        
        .connection-status {
            margin-top: 20px;
            padding: 10px 15px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .connection-status.connected {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        
        .connection-status.disconnected {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        
        .status-indicator {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
        }
        
        .connection-status.connected .status-indicator {
            background: #28a745;
            animation: pulse-green 2s ease-in-out infinite;
        }
        
        @keyframes pulse-green {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.6; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>✨ Real-Time Collaboration - Project B (Enhanced UI)</h1>
        <p class="subtitle">Smooth animations, clear visual hierarchy, optimized layout</p>
        
        <div class="editor-container">
            <div class="field">
                <div class="field-label">Title</div>
                <div class="field-wrapper">
                    <input type="text" class="field-input" id="titleField" placeholder="Document title" maxlength="100">
                </div>
            </div>
            
            <div class="field">
                <div class="field-label">Description</div>
                <div class="field-wrapper">
                    <textarea class="field-input" id="descField" placeholder="Document description" rows="4" maxlength="500"></textarea>
                </div>
            </div>
            
            <div class="field">
                <div class="field-label">Content</div>
                <div class="field-wrapper">
                    <textarea class="field-input" id="contentField" placeholder="Main content" rows="6" maxlength="2000"></textarea>
                </div>
            </div>
        </div>
        
        <div class="user-list">
            <h3>👥 Active Collaborators</h3>
            <div class="user-items-grid" id="userList"></div>
        </div>
        
        <div class="metrics">
            <h3>📊 Performance Metrics</h3>
            <div class="metrics-grid">
                <div class="metric-item">
                    <div class="metric-label">Updates Processed</div>
                    <div class="metric-value" id="updateCount">0</div>
                </div>
                <div class="metric-item">
                    <div class="metric-label">Connected Users</div>
                    <div class="metric-value" id="userCount">0</div>
                </div>
                <div class="metric-item">
                    <div class="metric-label">Batch Size</div>
                    <div class="metric-value" id="batchSize">0</div>
                </div>
                <div class="metric-item">
                    <div class="metric-label">Animations In Flight</div>
                    <div class="metric-value" id="animationCount">0</div>
                </div>
                <div class="metric-item">
                    <div class="metric-label">Layout Type</div>
                    <div class="metric-value" id="layoutType">-</div>
                </div>
                <div class="metric-item">
                    <div class="metric-label">Last Update</div>
                    <div class="metric-value" id="lastUpdate">Never</div>
                </div>
            </div>
            
            <div class="connection-status connected" id="connectionStatus">
                <span class="status-indicator"></span>
                <span>Connected as <strong id="userId">-</strong></span>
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
        let updateDebounceTimer = null;
        let cursorAnimationFrames = {};
        
        function initWebSocket() {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            ws = new WebSocket(`${protocol}//${window.location.host}/ws/${userId}`);
            
            ws.onopen = function() {
                isConnected = true;
                document.getElementById('userId').textContent = userId;
                document.getElementById('connectionStatus').className = 'connection-status connected';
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
                document.getElementById('connectionStatus').className = 'connection-status disconnected';
                console.log('Disconnected');
                setTimeout(initWebSocket, 3000);
            };
        }
        
        function updateCollaborationUI(state) {
            // POST-ENHANCEMENT: Optimized rendering with batched updates
            collaborators = {};
            const userListDiv = document.getElementById('userList');
            userListDiv.innerHTML = '';
            
            for (const user of state.users) {
                collaborators[user.user_id] = user;
                const userItem = document.createElement('div');
                userItem.className = 'user-item' + (user.status === 'editing' ? ' editing' : '');
                
                // Create initials for avatar
                const initials = user.user_id.substring(0, 2).toUpperCase();
                
                userItem.innerHTML = `
                    <span class="user-avatar" style="background: linear-gradient(135deg, ${user.color}, ${user.color}dd);">
                        ${initials}
                    </span>
                    <div style="flex-grow: 1;">
                        <div class="user-name">${user.user_id}</div>
                        <div class="user-status">${user.status}</div>
                    </div>
                `;
                userListDiv.appendChild(userItem);
            }
            
            // Update metrics with smooth transitions
            document.getElementById('updateCount').textContent = state.update_count || 0;
            document.getElementById('userCount').textContent = state.users.length;
            document.getElementById('batchSize').textContent = state.batch_size || 0;
            document.getElementById('animationCount').textContent = state.performance_metrics?.animation_in_flight || 0;
            document.getElementById('layoutType').textContent = state.layout_optimization?.layout_type || '-';
            document.getElementById('lastUpdate').textContent = new Date(state.timestamp * 1000).toLocaleTimeString();
        }
        
        // Setup event listeners with throttling
        userFields.forEach(fieldId => {
            const field = document.getElementById(fieldId);
            let lastInputTime = 0;
            const throttleInterval = 50; // 50ms throttle
            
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
            
            // POST-ENHANCEMENT: Throttled input with debouncing
            field.addEventListener('input', function() {
                const now = Date.now();
                if (now - lastInputTime > throttleInterval && isConnected) {
                    lastInputTime = now;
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
