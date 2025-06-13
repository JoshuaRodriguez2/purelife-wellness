#!/bin/bash

# Start Unified AI Service (Chatbot + Voice AI in one service)
echo "🚀 Starting Unified AI Service..."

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

# Check if port is in use
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    echo "❌ Port 8000 is already in use. Please stop the existing service."
    exit 1
fi

# Create virtual environment if needed
echo "🐍 Setting up Python environment..."
if [ ! -d "venv" ]; then
    echo "   Creating virtual environment..."
    python3 -m venv venv
fi

# Install dependencies
echo "📦 Installing dependencies..."
source venv/bin/activate

# Install both chatbot and voice AI dependencies
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt > /dev/null 2>&1
fi

pip install -r requirements_elevenlabs.txt > /dev/null 2>&1

# Start unified service
echo "🎯 Starting unified service on port 8000..."
python unified_ai_service.py > unified_service.log 2>&1 &
SERVICE_PID=$!

# Save PID for easy management
echo "$SERVICE_PID" > .unified_service.pid

# Wait a moment for service to start
sleep 3

# Check if service is running
if kill -0 $SERVICE_PID 2>/dev/null; then
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Unified AI service is healthy"
    else
        echo "⚠️  Service may not be responding properly"
    fi
else
    echo "❌ Service failed to start"
    exit 1
fi

echo ""
echo "🎉 Unified AI Service started successfully!"
echo ""
echo "📊 Service Information:"
echo "   • URL: http://localhost:8000"
echo "   • PID: $SERVICE_PID"
echo "   • Docs: http://localhost:8000/docs"
echo ""
echo "🔗 Available Endpoints:"
echo "   • Chatbot: POST /api/chat"
echo "   • Voice AI: GET /api/elevenlabs-config"
echo "   • Health: GET /health"
echo "   • Status: GET /api/status"
echo ""
echo "📝 Logs: tail -f unified_service.log"
echo "🛑 Stop: ./stop_unified_service.sh"
echo ""
echo "🌐 Open your portfolio: http://localhost:8082"

deactivate 