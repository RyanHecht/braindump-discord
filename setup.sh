#!/bin/bash

# Brain-dump Discord Bot Setup Script

set -e

echo "================================"
echo "Brain-dump Discord Bot Setup"
echo "================================"
echo

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Check if FFmpeg is installed
echo
echo "Checking FFmpeg installation..."
if command -v ffmpeg &> /dev/null; then
    echo "✓ FFmpeg is installed"
else
    echo "✗ FFmpeg is not installed"
    echo "Please install FFmpeg:"
    echo "  Ubuntu/Debian: sudo apt install ffmpeg"
    echo "  MacOS: brew install ffmpeg"
    echo "  Windows: Download from https://ffmpeg.org/download.html"
    exit 1
fi

# Create virtual environment
echo
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Create .env file if it doesn't exist
echo
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo
    echo "⚠️  IMPORTANT: Edit .env file with your credentials:"
    echo "   - DISCORD_TOKEN"
    echo "   - VOICE_CHANNEL_ID"
    echo "   - GITHUB_TOKEN"
    echo "   - GITHUB_REPO"
else
    echo "✓ .env file already exists"
fi

echo
echo "================================"
echo "Setup complete!"
echo "================================"
echo
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Create jargon.txt in your GitHub repository"
echo "3. Run: source venv/bin/activate"
echo "4. Run: python bot.py"
echo
