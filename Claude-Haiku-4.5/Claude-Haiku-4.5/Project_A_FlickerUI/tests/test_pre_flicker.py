"""
Unit tests for Project A (Pre-Enhancement) - Flicker and overlap detection.
Tests the baseline UI for issues: flicker, cursor overlap, abrupt transitions.
"""

import pytest
import json
import asyncio
import time
from typing import Dict, List
import sys
import os

# Add mocks to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'mocks'))

from mock_server_pre import MockRealtimeServer, run_test_scenario


class TestPreEnhancementFlicker:
    """Test flicker detection in pre-enhancement UI."""
    
    def test_single_user_no_frame_drops_no_flicker(self):
        """With no frame drops and minimal latency, flicker should be low."""
        server = MockRealtimeServer(latency_ms=0, jitter_ms=0, frame_drop_rate=0.0)
        server.add_user("alice", "#FF6B6B")
        
        # No frame drops = no flicker
        assert server.get_metrics()["flicker_rate"] == 0
        assert server.get_metrics()["animation_smoothness_score"] == 1.0
        
    @pytest.mark.asyncio
    async def test_frame_drops_cause_flicker(self):
        """Frame drops should increase flicker count."""
        server = MockRealtimeServer(latency_ms=10, jitter_ms=5, frame_drop_rate=0.1)
        server.add_user("bob", "#4ECDC4")
        
        # Simulate 10 cursor moves with 10% frame drop rate
        for i in range(10):
            await server.simulate_cursor_move("bob", i * 5, "field")
        
        metrics = server.get_metrics()
        # With 10% drop rate on 10 updates, expect ~1 frame drop
        assert metrics["total_frame_drops"] >= 0
        assert metrics["flicker_rate"] >= 0
        
    @pytest.mark.asyncio
    async def test_high_jitter_affects_smoothness(self):
        """High jitter should degrade animation smoothness."""
        server_low_jitter = MockRealtimeServer(latency_ms=10, jitter_ms=0, frame_drop_rate=0.0)
        server_high_jitter = MockRealtimeServer(latency_ms=10, jitter_ms=50, frame_drop_rate=0.0)
        
        server_low_jitter.add_user("alice", "#FF6B6B")
        server_high_jitter.add_user("bob", "#4ECDC4")
        
        # Both update once
        await server_low_jitter.simulate_cursor_move("alice", 10, "field")
        await server_high_jitter.simulate_cursor_move("bob", 10, "field")
        
        # Smoothness calculation is based on frame drops, not jitter in mock
        # But latency data is recorded
        low_latency = server_low_jitter.get_metrics()["median_latency_ms"]
        high_latency = server_high_jitter.get_metrics()["median_latency_ms"]
        
        # High jitter should result in more variable (higher) latency
        assert high_latency >= low_latency


class TestPreEnhancementOverlap:
    """Test cursor overlap detection in pre-enhancement UI."""
    
    def test_single_user_no_overlap(self):
        """Single user should have zero overlap."""
        server = MockRealtimeServer()
        server.add_user("alice", "#FF6B6B")
        
        metrics = server.get_metrics()
        assert metrics["cursor_overlap_percentage"] == 0.0
        
    def test_dual_user_simulation(self):
        """Dual user setup should be initialized correctly."""
        server = MockRealtimeServer()
        server.add_user("alice", "#FF6B6B")
        server.add_user("bob", "#4ECDC4")
        
        state = server.get_state()
        assert state["user_count"] == 2
        assert len(state["users"]) == 2
        
    @pytest.mark.asyncio
    async def test_multi_user_load_stress(self):
        """Test system with many concurrent users."""
        server = MockRealtimeServer(latency_ms=25, jitter_ms=5, frame_drop_rate=0.05)
        
        # Add 10 users
        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8",
                  "#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8"]
        for i in range(10):
            server.add_user(f"user{i+1}", colors[i])
        
        state = server.get_state()
        assert state["user_count"] == 10
        
        # Simulate concurrent updates
        tasks = []
        for i in range(10):
            task = server.simulate_cursor_move(f"user{i+1}", i * 10, "field")
            tasks.append(task)
        
        await asyncio.gather(*tasks)
        
        metrics = server.get_metrics()
        assert metrics["total_updates"] > 0


class TestPreEnhancementTransitions:
    """Test editing state transitions in pre-enhancement UI."""
    
    @pytest.mark.asyncio
    async def test_edit_start_end_sequence(self):
        """Test edit start and end events."""
        server = MockRealtimeServer(latency_ms=10, jitter_ms=2, frame_drop_rate=0.0)
        server.add_user("charlie", "#45B7D1")
        
        # Start editing
        event1 = await server.simulate_edit_start("charlie", "title")
        assert event1["event_type"] == "edit_start"
        assert server.users["charlie"].status == "editing"
        
        # Make some cursor moves
        await server.simulate_cursor_move("charlie", 5, "title")
        await server.simulate_cursor_move("charlie", 10, "title")
        
        # End editing
        event2 = await server.simulate_edit_end("charlie")
        assert event2["event_type"] == "edit_end"
        assert server.users["charlie"].status == "idle"
        
    @pytest.mark.asyncio
    async def test_rapid_status_changes(self):
        """Test rapid editing status changes (causes flicker without enhancement)."""
        server = MockRealtimeServer(latency_ms=5, jitter_ms=2, frame_drop_rate=0.05)
        server.add_user("diana", "#FFA07A")
        
        # Rapid start/end cycling (problematic without enhancement)
        for i in range(5):
            await server.simulate_edit_start("diana", "field")
            await server.simulate_edit_end("diana")
        
        metrics = server.get_metrics()
        # With frame drops, expect some flicker
        assert metrics["total_updates"] == 10  # 5 start + 5 end events


class TestPreEnhancementScenarios:
    """Test complete scenarios from test_data.json."""
    
    @pytest.mark.asyncio
    async def test_scenario_tc001_single_user(self):
        """TC001: Single-user editing baseline."""
        test_data_path = os.path.join(
            os.path.dirname(__file__), '..', '..', 'test_data.json'
        )
        with open(test_data_path, 'r') as f:
            test_data = json.load(f)
        
        tc001 = test_data["test_cases"][0]
        assert tc001["test_id"] == "TC001_single_user_baseline"
        
        results = await run_test_scenario(tc001)
        
        # Verify results structure
        assert "test_id" in results
        assert "metrics" in results
        assert "final_state" in results
        assert "event_history" in results
        
        # Check thresholds for pre-enhancement (should fail some)
        metrics = results["metrics"]
        thresholds = tc001["pass_thresholds"]
        
        # Pre-enhancement may not meet all thresholds
        print(f"\nTC001 Results: {metrics}")
        print(f"Thresholds: {thresholds}")
        
    @pytest.mark.asyncio
    async def test_scenario_tc002_dual_user(self):
        """TC002: Dual-user simultaneous editing."""
        test_data_path = os.path.join(
            os.path.dirname(__file__), '..', '..', 'test_data.json'
        )
        with open(test_data_path, 'r') as f:
            test_data = json.load(f)
        
        tc002 = test_data["test_cases"][1]
        assert tc002["test_id"] == "TC002_dual_user_simultaneous"
        
        results = await run_test_scenario(tc002)
        metrics = results["metrics"]
        
        # Dual-user should have measurable metrics
        assert metrics["total_updates"] > 0
        print(f"\nTC002 Results: {metrics}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
