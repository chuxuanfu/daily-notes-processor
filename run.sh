#!/bin/bash

# Daily Notes Processor - Run Script
# This script runs the daily notes processor

set -e  # Exit on error

echo "=================================="
echo "Daily Notes Processor"
echo "=================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found"
    echo "Please run setup.sh first:"
    echo "  chmod +x setup.sh"
    echo "  ./setup.sh"
    exit 1
fi

# Check if config.yaml exists
if [ ! -f "config.yaml" ]; then
    echo "Error: config.yaml not found"
    echo "Please run setup first:"
    echo "  ./setup.sh"
    exit 1
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "Warning: Ollama service doesn't appear to be running"
    echo "Please start Ollama in a separate terminal:"
    echo "  ollama serve"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Step 1: Export attachments first
echo ""
echo "Step 1: Export Attachments from Apple Notes"
echo "============================================"
./quick_export.sh

# Step 2: Process the notes
echo ""
echo ""
echo "Step 2: Process Notes"
echo "============================================"

# Activate virtual environment
source venv/bin/activate

# Run the processor
echo "Starting Daily Notes Processor..."
echo ""
python src/main.py

# Deactivate virtual environment
deactivate

echo ""
echo "Done!"
