"""
Mock realtime server for Project A (Pre-Enhancement).
Simulates burst updates and unoptimized rendering without batching or throttling.
"""

import asyncio
import json
import random
from typing import List, Dict
from dataclasses import dataclass, asdict
import time

@dataclass
class MockUser:
    user_id: str
    position: int
    field: str
    status: str
    color: str

class MockRealtimeServer:
    """Simulates a real-time collaboration server with various network conditions."""
    
    def __init__(self, latency_ms=0, jitter_ms=0, frame_drop_rate=0.0):
        self.latency_ms = latency_ms
        self.jitter_ms = jitter_ms
        self.frame_drop_rate = frame_drop_rate
        self.users: Dict[str, MockUser] = {}
        self.update_history: List[Dict] = []
        self.flicker_count = 0
        self.overlap_events = []
        self.start_time = time.time()
        
    async def simulate_cursor_move(self, user_id: str, position: int, field: str):
        """Simulate cursor movement with network latency."""
        delay = self._calculate_delay()
        
        if random.random() < self.frame_drop_rate:
            # Frame dropped
            self.flicker_count += 1
            return None
            
        await asyncio.sleep(delay / 1000.0)
        
        if user_id in self.users:
            self.users[user_id].position = position
            self.users[user_id].field = field
            
        event = {
            "timestamp": time.time(),
            "event_type": "cursor_move",
            "user_id": user_id,
            "position": position,
            "field": field,
            "network_delay_ms": delay,
            "latency": self.latency_ms,
            "jitter": self.jitter_ms,
            "frame_dropped": False
        }
        
        self.update_history.append(event)
        return event
        
    async def simulate_edit_start(self, user_id: str, field: str):
        """Simulate edit start without smooth fade-in."""
        delay = self._calculate_delay()
        await asyncio.sleep(delay / 1000.0)
        
        if user_id in self.users:
            self.users[user_id].status = "editing"
            self.users[user_id].field = field
            
        event = {
            "timestamp": time.time(),
            "event_type": "edit_start",
            "user_id": user_id,
            "field": field,
            "network_delay_ms": delay
        }
        
        self.update_history.append(event)
        return event
        
    async def simulate_edit_end(self, user_id: str):
        """Simulate edit end without smooth fade-out."""
        delay = self._calculate_delay()
        await asyncio.sleep(delay / 1000.0)
        
        if user_id in self.users:
            self.users[user_id].status = "idle"
            
        event = {
            "timestamp": time.time(),
            "event_type": "edit_end",
            "user_id": user_id,
            "network_delay_ms": delay
        }
        
        self.update_history.append(event)
        return event
        
    def add_user(self, user_id: str, color: str):
        """Add a user to the mock server."""
        self.users[user_id] = MockUser(
            user_id=user_id,
            position=0,
            field="",
            status="idle",
            color=color
        )
        
    def remove_user(self, user_id: str):
        """Remove a user from the mock server."""
        if user_id in self.users:
            del self.users[user_id]
            
    def get_state(self) -> Dict:
        """Get current state of all users."""
        return {
            "timestamp": time.time(),
            "users": [asdict(user) for user in self.users.values()],
            "user_count": len(self.users),
            "update_count": len(self.update_history)
        }
        
    def get_metrics(self) -> Dict:
        """Calculate metrics for this simulation."""
        if not self.update_history:
            return {
                "flicker_rate": 0,
                "cursor_overlap_percentage": 0,
                "median_latency_ms": 0,
                "animation_smoothness_score": 1.0
            }
        
        # Calculate flicker rate (per 100 updates)
        flicker_rate = (self.flicker_count / len(self.update_history)) * 100 if self.update_history else 0
        
        # Calculate latencies
        latencies = [
            e.get("network_delay_ms", 0) for e in self.update_history
            if e.get("event_type") == "cursor_move"
        ]
        median_latency = sorted(latencies)[len(latencies)//2] if latencies else 0
        
        # Calculate overlap (mock: simulate based on frame drops)
        overlap_percentage = min(100, self.flicker_count * 2.5) if self.update_history else 0
        
        # Calculate smoothness (1.0 = perfect, degraded by frame drops)
        smoothness = max(0.5, 1.0 - (self.flicker_count / max(1, len(self.update_history)) * 0.5))
        
        return {
            "flicker_rate": flicker_rate,
            "cursor_overlap_percentage": overlap_percentage,
            "median_latency_ms": median_latency,
            "animation_smoothness_score": smoothness,
            "total_updates": len(self.update_history),
            "total_frame_drops": self.flicker_count
        }
        
    def _calculate_delay(self) -> float:
        """Calculate network delay with jitter."""
        jitter = random.uniform(-self.jitter_ms, self.jitter_ms)
        return max(0, self.latency_ms + jitter)


async def run_test_scenario(test_case: Dict) -> Dict:
    """
    Execute a test scenario with the mock server.
    
    Returns:
        dict: Results containing metrics and event history
    """
    init_state = test_case["initial_state"]
    network_cond = test_case["network_conditions"]
    events = test_case["event_sequence"]
    
    # Create mock server with network conditions
    server = MockRealtimeServer(
        latency_ms=network_cond["latency_ms"],
        jitter_ms=network_cond["jitter_ms"],
        frame_drop_rate=network_cond["frame_drop_rate"]
    )
    
    # Add users
    colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8"]
    for i, user in enumerate(init_state["active_users"]):
        server.add_user(user, colors[i % len(colors)])
    
    # Execute event sequence with timing
    start_time = time.time()
    event_tasks = []
    
    for event in events:
        event_type = event["event_type"]
        user_id = event["user_id"]
        timestamp = event["timestamp"] / 1000.0  # Convert to seconds
        
        if event_type == "cursor_move":
            task = asyncio.create_task(server.simulate_cursor_move(
                user_id,
                event["pos"],
                event.get("field", "")
            ))
        elif event_type == "edit_start":
            task = asyncio.create_task(server.simulate_edit_start(
                user_id,
                event.get("field", "")
            ))
        elif event_type == "edit_end":
            task = asyncio.create_task(server.simulate_edit_end(user_id))
        
        # Schedule task with timing
        await asyncio.sleep(0.01)  # Small delay between events
        event_tasks.append(task)
    
    # Wait for all tasks
    if event_tasks:
        await asyncio.gather(*event_tasks)
    
    # Compile results
    results = {
        "test_id": test_case["test_id"],
        "description": test_case["description"],
        "metrics": server.get_metrics(),
        "final_state": server.get_state(),
        "event_history": server.update_history,
        "execution_time_ms": (time.time() - start_time) * 1000
    }
    
    return results
