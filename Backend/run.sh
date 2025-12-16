#!/bin/bash

# Ensure we are in the project root
cd "$(dirname "$0")"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Error: 'venv' directory not found. Please create it first."
    exit 1
fi

# Run the application using the venv python explicitly
# This avoids issues where 'python' resolves to pyenv shims
echo "Starting application..."
./venv/bin/python src/app/main.py
