#!/bin/bash

# Ensure we are in the project root
cd "$(dirname "$0")"

# Export project root to PYTHONPATH
export PYTHONPATH=$PYTHONPATH:$(pwd)/job_scout

# Detect if venv or .venv exists in parent dir
if [ -d "../venv" ]; then
    VENV_DIR="../venv"
elif [ -d "../.venv" ]; then
    VENV_DIR="../.venv"
else
    echo "Error: Virtual environment not found (checked '../venv' and '../.venv')"
    exit 1
fi

# Export project root to PYTHONPATH
export PYTHONPATH=$PYTHONPATH:$(pwd)/..

# Run the scraper
echo "Starting AI Job Scraper with $VENV_DIR/bin/python..."
"$VENV_DIR/bin/python" scripts/run_scraper.py
