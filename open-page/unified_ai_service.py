import os
import asyncio
from typing import AsyncGenerator
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import uvicorn

# Import your existing chatbot functionality
import sys
sys.path.append('./chatbot')

try:
    from chatbot.app import app as chatbot_app
    CHATBOT_AVAILABLE = True
except ImportError:
    CHATBOT_AVAILABLE = False
    print("⚠️ Chatbot module not available")

app = FastAPI(title="Joshua's AI Portfolio Services", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount chatbot app if available
if CHATBOT_AVAILABLE:
    app.mount("/chat", chatbot_app)

# Pydantic models
class ChatMessage(BaseModel):
    message: str

class ElevenLabsConfig(BaseModel):
    apiKey: str
    agentId: str

class HealthResponse(BaseModel):
    status: str
    services: dict

# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check for all services"""
    services = {
        "chatbot": "healthy",
        "voice_ai": "healthy" if os.getenv("ELEVENLABS_API_KEY") and os.getenv("ELEVENLABS_AGENT_ID") else "disabled"
    }
    
    return HealthResponse(
        status="healthy",
        services=services
    )

# Chatbot health endpoint (actual endpoints are mounted at /chat)
@app.get("/api/chat/health")
async def chat_health():
    """Health check for chatbot service"""
    if CHATBOT_AVAILABLE:
        return {"status": "healthy", "service": "chatbot", "mounted_at": "/chat"}
    else:
        return {"status": "unavailable", "service": "chatbot", "reason": "Module not loaded"}

# Voice AI endpoints
@app.get("/api/elevenlabs-config")
async def get_elevenlabs_config():
    """Get ElevenLabs API configuration from environment variables"""
    api_key = os.getenv("ELEVENLABS_API_KEY")
    agent_id = os.getenv("ELEVENLABS_AGENT_ID")
    
    if not api_key:
        raise HTTPException(status_code=404, detail="ElevenLabs API key not configured")
    
    if not agent_id:
        raise HTTPException(status_code=404, detail="ElevenLabs Agent ID not configured")
    
    return ElevenLabsConfig(apiKey=api_key, agentId=agent_id)

@app.get("/api/voice/health")
async def voice_health():
    """Health check for voice AI service"""
    api_key = os.getenv("ELEVENLABS_API_KEY")
    agent_id = os.getenv("ELEVENLABS_AGENT_ID")
    
    if api_key and agent_id:
        return {"status": "healthy", "service": "voice_ai"}
    else:
        return {"status": "disabled", "service": "voice_ai", "reason": "Missing configuration"}

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "message": "Joshua's AI Portfolio Services",
        "version": "1.0.0",
        "services": {
            "chatbot": "/chat/stream" if CHATBOT_AVAILABLE else "unavailable",
            "voice_ai": "/api/elevenlabs-config",
            "health": "/health"
        },
        "docs": "/docs"
    }

# Service status endpoint
@app.get("/api/status")
async def service_status():
    """Get detailed status of all services"""
    chatbot_status = "healthy"
    
    # Check voice AI configuration
    voice_ai_status = "healthy" if (
        os.getenv("ELEVENLABS_API_KEY") and 
        os.getenv("ELEVENLABS_AGENT_ID")
    ) else "disabled"
    
    return {
        "timestamp": asyncio.get_event_loop().time(),
        "services": {
            "chatbot": {
                "status": chatbot_status,
                "endpoint": "/api/chat",
                "description": "RAG-powered chatbot with portfolio knowledge"
            },
            "voice_ai": {
                "status": voice_ai_status,
                "endpoint": "/api/elevenlabs-config",
                "description": "ElevenLabs voice AI interview system"
            }
        },
        "environment": {
            "elevenlabs_configured": bool(os.getenv("ELEVENLABS_API_KEY")),
            "agent_configured": bool(os.getenv("ELEVENLABS_AGENT_ID"))
        }
    }

if __name__ == "__main__":
    print("🚀 Starting Unified AI Services...")
    print("📊 Service endpoints:")
    print("   • Chatbot: http://localhost:8000/api/chat")
    print("   • Voice AI: http://localhost:8000/api/elevenlabs-config")
    print("   • Health: http://localhost:8000/health")
    print("   • Docs: http://localhost:8000/docs")
    print("")
    
    # Check environment
    if not os.getenv("ELEVENLABS_API_KEY"):
        print("⚠️  ELEVENLABS_API_KEY not set - Voice AI will be disabled")
    if not os.getenv("ELEVENLABS_AGENT_ID"):
        print("⚠️  ELEVENLABS_AGENT_ID not set - Voice AI will be disabled")
    
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info"
    ) 