#!/bin/bash
# Install dependencies if needed
# pip install -r requirements.txt

# Create directories
mkdir -p uploads
mkdir -p models
mkdir -p static/results

# Run Flask App
echo "Starting Anomaly Detection Server..."
python3 app.py
