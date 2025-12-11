#!/bin/bash

# Ensure we are in the project root
cd "$(dirname "$0")"

# Export project root to PYTHONPATH
export PYTHONPATH=$PYTHONPATH:$(pwd)/job_scout

# Detect if venv or .venv exists in parent dir
VENV_DIR=""
if [ -d "../venv" ]; then
    VENV_DIR="../venv"
elif [ -d "../.venv" ]; then
    VENV_DIR="../.venv"
else
    echo "Error: Virtual environment not found in parent directory"
    exit 1
fi

# Start UI
echo "Starting AI Job Scout Dashboard..."
# Add parent dir to python path
export PYTHONPATH=$PYTHONPATH:$(pwd)/..
"$VENV_DIR/bin/uvicorn" app.main:app --reload --host 0.0.0.0 --port 8000 --log-level info
