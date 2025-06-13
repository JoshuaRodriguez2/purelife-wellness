#!/bin/bash

# Load environment variables from .env file
if [ -f .env ]; then
    echo "Loading environment variables from .env file..."
    export $(cat .env | grep -v '^#' | xargs)
    
    # Handle the typo in .env file where ELEVENLABS_API_KEY is misspelled as LEVENLABS_API_KEY
    if [ -n "$LEVENLABS_API_KEY" ] && [ -z "$ELEVENLABS_API_KEY" ]; then
        export ELEVENLABS_API_KEY="$LEVENLABS_API_KEY"
        echo "Fixed typo: using LEVENLABS_API_KEY as ELEVENLABS_API_KEY"
    fi
else
    echo "Warning: .env file not found"
fi

# Check if environment variables are set
if [ -z "$ELEVENLABS_API_KEY" ]; then
    echo "Error: ELEVENLABS_API_KEY not set"
    exit 1
fi

if [ -z "$ELEVENLABS_AGENT_ID" ]; then
    echo "Error: ELEVENLABS_AGENT_ID not set"
    exit 1
fi

echo "Environment variables loaded successfully"
echo "Starting ElevenLabs Voice AI service..."

# Use the main virtual environment (which has all packages)
if [ ! -d "venv" ]; then
    echo "Error: Main virtual environment 'venv' not found"
    exit 1
fi

source venv/bin/activate

# Start the service
echo "Starting service on port 8001..."
python elevenlabs_config.py 