#!/bin/bash
# Assuming running from job_scout directory
source ../venv/bin/activate
export PYTHONPATH=$PYTHONPATH:$(pwd)
python3 -m temporal.schedule
