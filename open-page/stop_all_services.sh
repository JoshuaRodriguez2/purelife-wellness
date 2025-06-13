#!/bin/bash

# Stop All AI Services
echo "🛑 Stopping Joshua's AI Portfolio Services..."

# Function to stop service by PID
stop_service() {
    local service_name=$1
    local pid_file=$2
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat "$pid_file")
        if [ ! -z "$pid" ] && kill -0 "$pid" 2>/dev/null; then
            echo "   Stopping $service_name (PID: $pid)..."
            kill "$pid"
            sleep 2
            
            # Force kill if still running
            if kill -0 "$pid" 2>/dev/null; then
                echo "   Force stopping $service_name..."
                kill -9 "$pid"
            fi
            
            echo "   ✅ $service_name stopped"
        else
            echo "   ⚠️  $service_name was not running"
        fi
        rm -f "$pid_file"
    else
        echo "   ⚠️  No PID file found for $service_name"
    fi
}

# Stop services
stop_service "Chatbot" ".chatbot.pid"
stop_service "Voice AI" ".voice_ai.pid"

# Also try to kill by port (backup method)
echo "🔍 Checking for remaining processes..."

# Kill any remaining processes on the ports
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "   Killing remaining processes on port 8000..."
    lsof -ti:8000 | xargs kill -9 2>/dev/null || true
fi

if lsof -Pi :8001 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "   Killing remaining processes on port 8001..."
    lsof -ti:8001 | xargs kill -9 2>/dev/null || true
fi

# Clean up log files (optional)
read -p "🗑️  Delete log files? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -f chatbot.log voice_ai.log
    echo "   ✅ Log files deleted"
fi

echo ""
echo "✅ All services stopped successfully!"
echo "   You can now restart with: ./start_all_services.sh" 