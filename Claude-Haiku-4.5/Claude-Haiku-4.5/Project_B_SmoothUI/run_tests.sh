#!/bin/bash
# Run all tests for Project B (Post-Enhancement)

echo "Running Project B Tests: Post-Enhancement Real-Time Collaboration UI"
echo "======================================================================"

# Activate virtual environment
source venv/bin/activate

# Create logs directory
mkdir -p logs
mkdir -p results
mkdir -p screenshots

LOG_FILE="logs/log_post.txt"
echo "Starting test run at $(date)" > $LOG_FILE

# Generate test results
echo ""
echo "Generating test results..."
python generate_results.py >> $LOG_FILE 2>&1
GENERATION_RESULT=$?

# Run smoothness tests
echo ""
echo "Running smoothness and optimization tests..."
pytest tests/test_post_smoothness.py -v -s >> $LOG_FILE 2>&1
SMOOTHNESS_TEST_RESULT=$?

# Run E2E tests
echo ""
echo "Running end-to-end tests..."
pytest tests/test_post_e2e.py -v -s >> $LOG_FILE 2>&1
E2E_TEST_RESULT=$?

# Generate summary
echo ""
echo "======================================================================"
echo "Test Results Summary"
echo "======================================================================"

if [ $SMOOTHNESS_TEST_RESULT -eq 0 ]; then
    echo "✓ Smoothness and optimization tests: PASSED"
else
    echo "✗ Smoothness and optimization tests: FAILED"
fi

if [ $E2E_TEST_RESULT -eq 0 ]; then
    echo "✓ End-to-end tests: PASSED"
else
    echo "✗ End-to-end tests: FAILED"
fi

echo ""
echo "Logs saved to: $LOG_FILE"
echo "Results saved to: results/results_post.json"
echo ""

# Return combined exit code
exit $((GENERATION_RESULT + SMOOTHNESS_TEST_RESULT + E2E_TEST_RESULT))
