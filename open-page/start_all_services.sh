#!/bin/bash

# Start All AI Services (Chatbot + Voice AI)
echo "🚀 Starting Joshua's AI Portfolio Services..."

# Load environment variables from .env file
if [ -f .env ]; then
    echo "📋 Loading environment variables from .env file..."
    export $(cat .env | grep -v '^#' | xargs)
    
    # Handle the typo in .env file where ELEVENLABS_API_KEY is misspelled as LEVENLABS_API_KEY
    if [ -n "$LEVENLABS_API_KEY" ] && [ -z "$ELEVENLABS_API_KEY" ]; then
        export ELEVENLABS_API_KEY="$LEVENLABS_API_KEY"
        echo "   Fixed typo: using LEVENLABS_API_KEY as ELEVENLABS_API_KEY"
    fi
else
    echo "⚠️  Warning: .env file not found"
fi

# Check if required environment variables are set
echo "📋 Checking environment variables..."

if [ -z "$ELEVENLABS_API_KEY" ]; then
    echo "⚠️  Warning: ELEVENLABS_API_KEY environment variable is not set"
    echo "   Voice AI will be disabled"
fi

if [ -z "$ELEVENLABS_AGENT_ID" ]; then
    echo "⚠️  Warning: ELEVENLABS_AGENT_ID environment variable is not set"
    echo "   Voice AI will be disabled"
fi

# Function to check if port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null ; then
        echo "⚠️  Port $1 is already in use"
        return 1
    else
        return 0
    fi
}

# Check ports
echo "🔍 Checking ports..."
if ! check_port 8000; then
    echo "❌ Port 8000 (Chatbot) is already in use. Please stop the existing service."
    exit 1
fi

if ! check_port 8001; then
    echo "❌ Port 8001 (Voice AI) is already in use. Please stop the existing service."
    exit 1
fi

# Create virtual environments if needed
echo "🐍 Setting up Python environments..."

if [ ! -d "venv" ]; then
    echo "   Creating chatbot virtual environment..."
    python3 -m venv venv
fi

# Using single venv for both services now

# Install dependencies
echo "📦 Installing dependencies..."

# Chatbot dependencies
echo "   Installing chatbot dependencies..."
source venv/bin/activate
if [ -f "chatbot/requirements.txt" ]; then
    pip install -r chatbot/requirements.txt > /dev/null 2>&1
else
    echo "⚠️  chatbot/requirements.txt not found"
fi
deactivate

# Voice AI dependencies (using main venv now)
echo "   Voice AI dependencies already installed in main venv"

# Start services in background
echo "🎯 Starting services..."

# Start chatbot service
echo "   Starting chatbot service on port 8000..."
source venv/bin/activate
if [ -f "chatbot/run_chatbot.py" ]; then
    cd chatbot && python run_chatbot.py > ../chatbot.log 2>&1 &
    CHATBOT_PID=$!
    cd ..
    echo "   ✅ Chatbot started (PID: $CHATBOT_PID)"
else
    echo "   ⚠️  chatbot/run_chatbot.py not found, skipping chatbot service"
    CHATBOT_PID=""
fi
deactivate

# Start voice AI service
echo "   Starting voice AI service on port 8001..."
echo "   Script \$0: $0"
echo "   dirname \$0: $(dirname "$0")"
echo "   Absolute script dir: $(cd "$(dirname "$0")"; pwd)"
echo "   PWD before cd: $(pwd)"
echo "   $0 as absolute: $(cd "$(dirname "$0")"; pwd)/$(basename "$0")"
echo "   Files in current directory:"
ls -l
cd "$(cd "$(dirname "$0")"; pwd)"
PYTHON_PATH="./venv/bin/python"
echo "   Current directory: $(pwd)"
echo "   Python path: $PYTHON_PATH"
echo "   Checking if elevenlabs_config.py exists: $(ls -la elevenlabs_config.py 2>/dev/null || echo 'NOT FOUND')"

# Start voice AI service in background
$PYTHON_PATH elevenlabs_config.py > voice_ai.log 2>&1 &
VOICE_AI_PID=$!
echo "   ✅ Voice AI started (PID: $VOICE_AI_PID)"

# Check if process is still running after a brief moment
sleep 2
if kill -0 $VOICE_AI_PID 2>/dev/null; then
    echo "   ✅ Voice AI process is still running"
else
    echo "   ❌ Voice AI process died immediately"
    echo "   Error log:"
    cat voice_ai.log 2>/dev/null || echo "   No log file found"
fi

# Wait a moment for services to start
sleep 3

# Check if services are running
echo "🔍 Checking service health..."

# Check chatbot
if [ ! -z "$CHATBOT_PID" ] && kill -0 $CHATBOT_PID 2>/dev/null; then
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "   ✅ Chatbot service is healthy"
    else
        echo "   ⚠️  Chatbot service may not be responding"
    fi
else
    echo "   ❌ Chatbot service failed to start"
fi

# Check voice AI
if kill -0 $VOICE_AI_PID 2>/dev/null; then
    if curl -s http://localhost:8001/health > /dev/null 2>&1; then
        echo "   ✅ Voice AI service is healthy"
    else
        echo "   ⚠️  Voice AI service may not be responding"
    fi
else
    echo "   ❌ Voice AI service failed to start"
fi

# Create PID file for easy management
echo "$CHATBOT_PID" > .chatbot.pid
echo "$VOICE_AI_PID" > .voice_ai.pid

echo ""
echo "🎉 Services started successfully!"
echo ""
echo "📊 Service Status:"
echo "   • Chatbot:  http://localhost:8000 (PID: $CHATBOT_PID)"
echo "   • Voice AI: http://localhost:8001 (PID: $VOICE_AI_PID)"
echo ""
echo "📝 Logs:"
echo "   • Chatbot:  tail -f chatbot.log"
echo "   • Voice AI: tail -f voice_ai.log"
echo ""
echo "🛑 To stop services: ./stop_all_services.sh"
echo ""
echo "🌐 Open your portfolio: http://localhost:8082" 