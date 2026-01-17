#!/bin/bash

# Daily Notes Processor - Setup Script
# This script helps set up the project for first-time use

set -e  # Exit on error

echo "=================================="
echo "Daily Notes Processor - Setup"
echo "=================================="
echo ""

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "Warning: This tool is designed for macOS (for Apple Notes access)"
    echo "Some features may not work on other operating systems."
    echo ""
fi

# Check Python version
echo "[1/7] Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    echo "✓ Python 3 found: $PYTHON_VERSION"
else
    echo "✗ Python 3 not found. Please install Python 3.9 or higher."
    exit 1
fi

# Check for Homebrew
echo ""
echo "[2/7] Checking for Homebrew..."
if command -v brew &> /dev/null; then
    echo "✓ Homebrew found"
else
    echo "✗ Homebrew not found"
    echo "Install Homebrew from: https://brew.sh"
    exit 1
fi

# Check for Ollama
echo ""
echo "[3/7] Checking for Ollama..."
if command -v ollama &> /dev/null; then
    echo "✓ Ollama found"
else
    echo "✗ Ollama not found"
    echo "Installing Ollama..."
    brew install ollama
fi

# Check for ffmpeg
echo ""
echo "[4/7] Checking for ffmpeg..."
if command -v ffmpeg &> /dev/null; then
    echo "✓ ffmpeg found"
else
    echo "✗ ffmpeg not found"
    echo "Installing ffmpeg..."
    brew install ffmpeg
fi

# Create virtual environment
echo ""
echo "[5/7] Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment and install dependencies
echo ""
echo "[6/7] Installing Python dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Set up configuration
echo ""
echo "[7/7] Setting up configuration..."

# Make configure script executable
chmod +x configure.sh

# Run configuration wizard
echo ""
echo "Running configuration wizard..."
./configure.sh

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Your Daily Notes Processor is ready to use!"
echo ""
echo "To start processing your notes:"
echo "   ./run.sh"
echo ""
echo "To reconfigure settings:"
echo "   ./configure.sh"
echo ""
echo "For detailed instructions, see README.md"
echo ""
