"""
End-to-end tests for Project A (Pre-Enhancement).
Simulates user interactions and captures rendering metrics.
"""

import pytest
import json
import asyncio
import sys
import os
import time
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'mocks'))

from mock_server_pre import MockRealtimeServer, run_test_scenario


class TestPreEnhancementE2E:
    """End-to-end tests for pre-enhancement UI."""
    
    @pytest.mark.asyncio
    async def test_e2e_single_user_workflow(self):
        """E2E: Single user editing workflow."""
        server = MockRealtimeServer(latency_ms=10, jitter_ms=2, frame_drop_rate=0.02)
        server.add_user("test_user", "#FF6B6B")
        
        # Simulate a user editing workflow
        await server.simulate_edit_start("test_user", "title")
        
        # Simulate typing with cursor movement
        for pos in range(0, 50, 5):
            await server.simulate_cursor_move("test_user", pos, "title")
        
        await server.simulate_edit_end("test_user")
        
        metrics = server.get_metrics()
        history = server.update_history
        
        assert len(history) > 0
        assert metrics["total_updates"] > 0
        assert metrics["animation_smoothness_score"] > 0
        
    @pytest.mark.asyncio
    async def test_e2e_multi_user_collaboration(self):
        """E2E: Multiple users collaborating simultaneously."""
        server = MockRealtimeServer(latency_ms=25, jitter_ms=5, frame_drop_rate=0.05)
        
        users = ["alice", "bob", "charlie"]
        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1"]
        
        for user, color in zip(users, colors):
            server.add_user(user, color)
        
        # Simulate concurrent editing
        tasks = []
        
        # Alice edits title
        tasks.append(server.simulate_edit_start("alice", "title"))
        await asyncio.sleep(0.01)
        
        # Bob edits description
        tasks.append(server.simulate_edit_start("bob", "description"))
        await asyncio.sleep(0.01)
        
        # Charlie views and makes a cursor move
        tasks.append(server.simulate_cursor_move("charlie", 10, "content"))
        
        # Concurrent cursor movements
        for i in range(5):
            tasks.append(server.simulate_cursor_move("alice", i * 10, "title"))
            tasks.append(server.simulate_cursor_move("bob", i * 5, "description"))
            await asyncio.sleep(0.01)
        
        await asyncio.gather(*tasks)
        
        # End edits
        await server.simulate_edit_end("alice")
        await server.simulate_edit_end("bob")
        
        state = server.get_state()
        metrics = server.get_metrics()
        
        assert state["user_count"] == 3
        assert metrics["total_updates"] > 10
        
    @pytest.mark.asyncio
    async def test_e2e_network_degradation(self):
        """E2E: Test with degraded network conditions."""
        server = MockRealtimeServer(
            latency_ms=100,
            jitter_ms=50,
            frame_drop_rate=0.15
        )
        server.add_user("network_test", "#98D8C8")
        
        # Simulate user activity with poor network
        await server.simulate_edit_start("network_test", "content")
        
        for pos in range(0, 100, 10):
            await server.simulate_cursor_move("network_test", pos, "content")
        
        await server.simulate_edit_end("network_test")
        
        metrics = server.get_metrics()
        
        # With frame drops, expect degraded smoothness
        assert metrics["total_frame_drops"] > 0
        assert metrics["median_latency_ms"] > 50
        assert metrics["animation_smoothness_score"] < 1.0
        
    @pytest.mark.asyncio
    async def test_e2e_rapid_user_join_leave(self):
        """E2E: Users rapidly joining and leaving."""
        server = MockRealtimeServer(latency_ms=15, jitter_ms=3, frame_drop_rate=0.03)
        
        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#FFA07A", "#98D8C8"]
        
        # Simulate users joining
        for i, color in enumerate(colors):
            server.add_user(f"user{i+1}", color)
            await asyncio.sleep(0.01)
        
        # Simulate activity
        for i in range(5):
            for j in range(1, 6):
                await server.simulate_cursor_move(f"user{j}", i * 10, "field")
        
        # Simulate users leaving
        for i in range(1, 6):
            server.remove_user(f"user{i}")
        
        state = server.get_state()
        assert state["user_count"] == 0
        
    @pytest.mark.asyncio
    async def test_all_test_scenarios(self):
        """Run all test scenarios from test_data.json."""
        test_data_path = os.path.join(
            os.path.dirname(__file__), '..', '..', 'test_data.json'
        )
        
        with open(test_data_path, 'r') as f:
            test_data = json.load(f)
        
        results_all = []
        
        for test_case in test_data["test_cases"]:
            print(f"\n\nRunning: {test_case['test_id']}")
            print(f"Description: {test_case['description']}")
            
            results = await run_test_scenario(test_case)
            results_all.append(results)
            
            # Print metrics
            metrics = results["metrics"]
            thresholds = test_case["pass_thresholds"]
            
            print(f"Metrics: {metrics}")
            print(f"Thresholds: {thresholds}")
            
            # Check some basic assertions
            assert results["test_id"] == test_case["test_id"]
            assert results["metrics"]["total_updates"] >= 0
            assert results["execution_time_ms"] > 0
        
        # Save results
        results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
        os.makedirs(results_dir, exist_ok=True)
        
        with open(os.path.join(results_dir, 'results_pre.json'), 'w') as f:
            json.dump(results_all, f, indent=2)
        
        print(f"\n\nResults saved to results_pre.json")
        print(f"Total test cases: {len(results_all)}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
