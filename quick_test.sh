#!/bin/bash
# Quick test: Solve 2 hard problems and submit

echo "=== Quick Test: 2 Hard Problems ==="
echo ""
echo "Configuration:"
echo "  - Problem Difficulty: hard"
echo "  - Max Problems: 2"
echo "  - Training Cycles: 1"
echo "  - Auto-upload: disabled"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env configuration..."
    cat > .env << 'EOF'
HUGGINGFACE_TOKEN=
TRAINING_INTERVAL=600
MAX_TRAINING_CYCLES=1
AUTO_UPLOAD=false
FULL_AUTOMATION=true
PROBLEM_DIFFICULTY=hard
MAX_PROBLEMS_PER_CYCLE=2
EOF
fi

echo "Starting automation..."
echo "Press Ctrl+C to stop at any time"
echo ""

python3 training_automation.py
