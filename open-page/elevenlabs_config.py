import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ElevenLabsConfig(BaseModel):
    apiKey: str
    agentId: str

@app.get("/")
async def root():
    """Root endpoint to verify service is running"""
    return {"message": "ElevenLabs Voice AI Service is running", "endpoints": ["/api/elevenlabs-config", "/health"]}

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

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001) 