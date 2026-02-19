#!/bin/bash
# Install dependencies if needed
# pip install -r requirements.txt

# Create directories
mkdir -p uploads
mkdir -p models
mkdir -p static/results

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "Activating virtual environment..."
    source venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# Run Flask App
echo "Starting Anomaly Detection Server..."
python3 app.py
