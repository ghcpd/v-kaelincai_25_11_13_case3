#!/bin/bash
# Run all tests for Project A (Pre-Enhancement)

echo "Running Project A Tests: Pre-Enhancement Real-Time Collaboration UI"
echo "======================================================================"

# Activate virtual environment
source venv/bin/activate

# Create logs directory
mkdir -p logs
mkdir -p results
mkdir -p screenshots

LOG_FILE="logs/log_pre.txt"
echo "Starting test run at $(date)" > $LOG_FILE

# Generate test results
echo ""
echo "Generating test results..."
python generate_results.py >> $LOG_FILE 2>&1
GENERATION_RESULT=$?

# Run unit tests for flicker detection
echo ""
echo "Running flicker detection tests..."
pytest tests/test_pre_flicker.py -v -s >> $LOG_FILE 2>&1
FLICKER_TEST_RESULT=$?

# Run E2E tests
echo ""
echo "Running end-to-end tests..."
pytest tests/test_pre_e2e.py -v -s >> $LOG_FILE 2>&1
E2E_TEST_RESULT=$?

# Generate summary
echo ""
echo "======================================================================"
echo "Test Results Summary"
echo "======================================================================"

if [ $FLICKER_TEST_RESULT -eq 0 ]; then
    echo "✓ Flicker detection tests: PASSED"
else
    echo "✗ Flicker detection tests: FAILED"
fi

if [ $E2E_TEST_RESULT -eq 0 ]; then
    echo "✓ End-to-end tests: PASSED"
else
    echo "✗ End-to-end tests: FAILED"
fi

echo ""
echo "Logs saved to: $LOG_FILE"
echo "Results saved to: results/results_pre.json"
echo ""

# Return combined exit code
exit $((GENERATION_RESULT + FLICKER_TEST_RESULT + E2E_TEST_RESULT))
