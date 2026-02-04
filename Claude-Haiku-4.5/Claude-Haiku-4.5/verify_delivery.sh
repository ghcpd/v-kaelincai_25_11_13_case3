#!/bin/bash
# Quick verification script to validate all components are in place

echo "╔════════════════════════════════════════════════════════════════════════╗"
echo "║  Real-Time Collaboration UI Enhancement - Delivery Verification       ║"
echo "╚════════════════════════════════════════════════════════════════════════╝"
echo ""

MISSING=0
FOUND=0

# Function to check file existence
check_file() {
    if [ -f "$1" ]; then
        echo "  ✓ $1"
        ((FOUND++))
    else
        echo "  ✗ MISSING: $1"
        ((MISSING++))
    fi
}

# Function to check directory existence
check_dir() {
    if [ -d "$1" ]; then
        echo "  ✓ $1/"
        ((FOUND++))
    else
        echo "  ✗ MISSING: $1/"
        ((MISSING++))
    fi
}

echo "PROJECT A: Pre-Enhancement (Baseline with Flicker Issues)"
echo "=========================================================="
check_dir "Project_A_FlickerUI"
check_file "Project_A_FlickerUI/README.md" || echo "  ℹ README in root"
check_file "Project_A_FlickerUI/requirements.txt"
check_file "Project_A_FlickerUI/setup.sh"
check_file "Project_A_FlickerUI/run_tests.sh"
check_file "Project_A_FlickerUI/src/app.py"
check_file "Project_A_FlickerUI/mocks/mock_server_pre.py"
check_file "Project_A_FlickerUI/mocks/__init__.py"
check_file "Project_A_FlickerUI/data/test_data.json"
check_file "Project_A_FlickerUI/tests/test_pre_flicker.py"
check_file "Project_A_FlickerUI/tests/test_pre_e2e.py"
check_file "Project_A_FlickerUI/tests/__init__.py"
check_file "Project_A_FlickerUI/generate_results.py"
check_dir "Project_A_FlickerUI/results"
check_dir "Project_A_FlickerUI/logs"
check_dir "Project_A_FlickerUI/screenshots"

echo ""
echo "PROJECT B: Post-Enhancement (Optimized UI)"
echo "=========================================="
check_dir "Project_B_SmoothUI"
check_file "Project_B_SmoothUI/requirements.txt"
check_file "Project_B_SmoothUI/setup.sh"
check_file "Project_B_SmoothUI/run_tests.sh"
check_file "Project_B_SmoothUI/src/app.py"
check_file "Project_B_SmoothUI/mocks/mock_server_post.py"
check_file "Project_B_SmoothUI/mocks/__init__.py"
check_file "Project_B_SmoothUI/data/test_data.json"
check_file "Project_B_SmoothUI/tests/test_post_smoothness.py"
check_file "Project_B_SmoothUI/tests/test_post_e2e.py"
check_file "Project_B_SmoothUI/tests/__init__.py"
check_file "Project_B_SmoothUI/generate_results.py"
check_dir "Project_B_SmoothUI/results"
check_dir "Project_B_SmoothUI/logs"
check_dir "Project_B_SmoothUI/screenshots"

echo ""
echo "SHARED ARTIFACTS"
echo "================"
check_file "test_data.json"
check_file "run_all.sh"
check_file "README.md"
check_file "ARCHITECTURE.md"
check_dir "results"

echo ""
echo "═══════════════════════════════════════════════════════════════════════════"
echo "VERIFICATION SUMMARY"
echo "═══════════════════════════════════════════════════════════════════════════"
echo ""
echo "Files & Directories Found: $FOUND"
echo "Missing Components: $MISSING"
echo ""

if [ $MISSING -eq 0 ]; then
    echo "✓ ALL COMPONENTS PRESENT"
    echo ""
    echo "NEXT STEPS:"
    echo "1. Run: bash run_all.sh         # Execute both projects"
    echo "2. View: compare_report.md      # Read comparison report"
    echo "3. Check: results/               # View aggregated results"
    echo ""
    exit 0
else
    echo "✗ SOME COMPONENTS MISSING"
    echo "Please verify file creation and directory structure."
    echo ""
    exit 1
fi
