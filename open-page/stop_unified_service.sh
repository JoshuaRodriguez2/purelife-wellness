#!/bin/bash

# Stop Unified AI Service
echo "🛑 Stopping Unified AI Service..."

# Stop service by PID
if [ -f ".unified_service.pid" ]; then
    PID=$(cat ".unified_service.pid")
    if [ ! -z "$PID" ] && kill -0 "$PID" 2>/dev/null; then
        echo "   Stopping service (PID: $PID)..."
        kill "$PID"
        sleep 2
        
        # Force kill if still running
        if kill -0 "$PID" 2>/dev/null; then
            echo "   Force stopping service..."
            kill -9 "$PID"
        fi
        
        echo "   ✅ Service stopped"
    else
        echo "   ⚠️  Service was not running"
    fi
    rm -f ".unified_service.pid"
else
    echo "   ⚠️  No PID file found"
fi

# Also try to kill by port (backup method)
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1; then
    echo "   Killing remaining processes on port 8000..."
    lsof -ti:8000 | xargs kill -9 2>/dev/null || true
fi

# Clean up log files (optional)
read -p "🗑️  Delete log file? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    rm -f unified_service.log
    echo "   ✅ Log file deleted"
fi

echo ""
echo "✅ Unified AI service stopped successfully!"
echo "   You can restart with: ./start_unified_service.sh" 