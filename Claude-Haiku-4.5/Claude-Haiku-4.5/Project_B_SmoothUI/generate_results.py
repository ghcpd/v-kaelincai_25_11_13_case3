"""
Generate sample results and create visual reports for Project B (Post-Enhancement).
This script simulates test execution and generates results_post.json.
"""

import json
import asyncio
import sys
import os
from pathlib import Path

# Add mocks to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'mocks'))

from mock_server_post import run_optimized_test_scenario


async def generate_all_results():
    """Run all test scenarios and generate results."""
    
    # Load test data
    test_data_path = os.path.join(
        os.path.dirname(__file__), '..', 'test_data.json'
    )
    
    with open(test_data_path, 'r') as f:
        test_data = json.load(f)
    
    results = []
    
    print("=" * 70)
    print("Project B: Post-Enhancement Test Results")
    print("=" * 70)
    print()
    
    for i, test_case in enumerate(test_data["test_cases"], 1):
        test_id = test_case["test_id"]
        print(f"[{i}/5] Running {test_id}...")
        print(f"      {test_case['description']}")
        
        # Run the test scenario
        result = await run_optimized_test_scenario(test_case)
        results.append(result)
        
        # Print metrics
        metrics = result["metrics"]
        print(f"      Flicker Rate: {metrics['flicker_rate']:.1f}%")
        print(f"      Overlap: {metrics['cursor_overlap_percentage']:.1f}%")
        print(f"      Smoothness: {metrics['animation_smoothness_score']:.3f}")
        print(f"      Throttle Efficiency: {metrics['throttle_efficiency_percent']:.1f}%")
        print(f"      Updates: {metrics['total_updates']}")
        print()
    
    # Save results
    results_dir = os.path.join(os.path.dirname(__file__), 'results')
    os.makedirs(results_dir, exist_ok=True)
    
    results_file = os.path.join(results_dir, 'results_post.json')
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print("=" * 70)
    print("Results saved to: results/results_post.json")
    print("=" * 70)
    print()
    
    # Print summary
    print("SUMMARY")
    print("-" * 70)
    print(f"Total Tests: {len(results)}")
    print()
    print("Metric Averages:")
    
    if results:
        avg_flicker = sum(r["metrics"]["flicker_rate"] for r in results) / len(results)
        avg_overlap = sum(r["metrics"]["cursor_overlap_percentage"] for r in results) / len(results)
        avg_smoothness = sum(r["metrics"]["animation_smoothness_score"] for r in results) / len(results)
        avg_throttle = sum(r["metrics"]["throttle_efficiency_percent"] for r in results) / len(results)
        avg_updates = sum(r["metrics"]["total_updates"] for r in results) / len(results)
        
        print(f"  Flicker Rate: {avg_flicker:.1f}%")
        print(f"  Cursor Overlap: {avg_overlap:.1f}%")
        print(f"  Animation Smoothness: {avg_smoothness:.3f}")
        print(f"  Throttle Efficiency: {avg_throttle:.1f}%")
        print(f"  Avg Updates/Test: {avg_updates:.0f}")
    
    print()


if __name__ == "__main__":
    asyncio.run(generate_all_results())
