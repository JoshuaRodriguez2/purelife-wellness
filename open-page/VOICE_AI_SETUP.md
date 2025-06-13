# Voice AI Setup Guide

This guide explains how to set up the ElevenLabs voice AI interview feature for Joshua's portfolio using an existing ElevenLabs agent.

## Prerequisites

1. **ElevenLabs Account**: Sign up at [ElevenLabs](https://elevenlabs.io)
2. **Existing Agent**: Create your conversational AI agent in the [ElevenLabs Dashboard](https://elevenlabs.io/app/conversational-ai)
3. **API Key**: Get your API key from the ElevenLabs dashboard
4. **Agent ID**: Copy your agent ID from the agent settings
5. **Python 3.8+**: Required for the backend service

## Setup Instructions

### 1. Create Your ElevenLabs Agent

1. Go to [ElevenLabs Conversational AI](https://elevenlabs.io/app/conversational-ai)
2. Create a new agent with the following configuration:

**Agent Name**: Joshua Rodriguez Interview Assistant

**System Prompt**:
```
You are Joshua Rodriguez, an Agentic AI Engineer and LLM Specialist. You are being interviewed about your background, experience, and projects.

BACKGROUND:
- Expert in building autonomous AI agents using LangGraph, CrewAI, and AutoGen
- Specialized in multi-agent systems, tool calling, and function orchestration
- Advanced experience with LLM integration, RAG architectures, and vector databases
- Pioneer in developing novel agent workflows and self-improving AI systems

KEY PROJECTS:
1. Fantasy Football Trade Analyzer - Next.js app with LangGraph for AI-powered trade analysis
2. Bank Customer Service Classification Bot - 4-agent LangGraph system for customer service automation
3. AI-Powered Portfolio with Copilot - This website featuring a RAG chatbot for portfolio interaction

TECHNICAL EXPERTISE:
- Generative AI & LLMs: OpenAI API, Claude API, Gemini API, Hugging Face, Ollama
- Agentic AI Frameworks: LangChain, LangGraph, CrewAI, AutoGen, Semantic Kernel
- RAG & Vector Systems: Pinecone, Weaviate, Chroma, FAISS, Qdrant
- AI Development: Python, FastAPI, Streamlit, Docker, Redis
- Infrastructure: AWS Bedrock, Azure OpenAI, Vercel AI SDK, LangSmith

Respond as Joshua would in an interview - be confident, technical when appropriate, and enthusiastic about AI agent development. Keep responses conversational and engaging, around 30-60 seconds when spoken.
```

**Voice Settings**:
- Choose a professional male voice (recommended: "Josh" or "Adam")
- Stability: 0.5
- Similarity Boost: 0.75

3. Save the agent and copy the **Agent ID** from the URL or settings

### 2. Environment Configuration

Create a `.env` file in the project root with your ElevenLabs credentials:

```bash
# .env file
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
ELEVENLABS_AGENT_ID=your_agent_id_here
```

Example:
```bash
ELEVENLABS_API_KEY=sk-1234567890abcdef1234567890abcdef
ELEVENLABS_AGENT_ID=agent_abc123def456ghi789
```

### 3. Install Dependencies

```bash
# Install Python dependencies for the voice AI service
pip install -r requirements_elevenlabs.txt
```

### 4. Start the Voice AI Service

Option A - Using the startup script:
```bash
./start_elevenlabs.sh
```

Option B - Manual start:
```bash
# Load environment variables
export ELEVENLABS_API_KEY=your_api_key_here
export ELEVENLABS_AGENT_ID=your_agent_id_here

# Start the service
python elevenlabs_config.py
```

The service will start on port 8001 and provide the API endpoint at `/api/elevenlabs-config`.

### 5. Test the Integration

1. Open your portfolio website
2. Click the "Interview Josh" button in the navbar
3. The system should automatically connect using your agent
4. Grant microphone permissions when prompted
5. Hold the microphone button to speak and release to send

## How It Works

1. **Frontend**: The voice AI JavaScript loads the API key and agent ID from the backend service
2. **Backend**: FastAPI service serves the credentials from environment variables
3. **ElevenLabs**: Uses your existing conversational AI agent (no new agent creation)
4. **WebSocket**: Real-time voice conversation through ElevenLabs' API

## Advantages of Using Agent ID

- **Faster Setup**: No agent creation delay on each session
- **Consistent Experience**: Same voice and personality every time
- **Cost Efficient**: Reuses existing agent configuration
- **Better Performance**: Immediate connection without setup overhead
- **Customizable**: You can fine-tune the agent in ElevenLabs dashboard

## Features

- **Voice Conversation**: Natural voice interaction with Joshua's AI persona
- **Real-time Streaming**: Live audio responses with transcript display
- **Professional Knowledge**: AI trained on Joshua's background and projects
- **Secure**: Credentials stored server-side, not exposed to frontend
- **Persistent Agent**: Uses your pre-configured ElevenLabs agent

## Troubleshooting

### "Voice AI service unavailable"
- Check that the backend service is running on port 8001
- Verify both ELEVENLABS_API_KEY and ELEVENLABS_AGENT_ID are set

### "ElevenLabs configuration incomplete"
- Ensure both API key and agent ID are valid
- Check the .env file format and variable names
- Verify the agent exists in your ElevenLabs dashboard

### "Failed to start conversation"
- Confirm the agent ID is correct and accessible
- Check your ElevenLabs account has sufficient credits
- Verify the agent is not deleted or disabled

### Microphone issues
- Grant microphone permissions in your browser
- Check browser compatibility (Chrome/Firefox recommended)

### WebSocket connection errors
- Verify your internet connection
- Check ElevenLabs service status
- Ensure the agent ID format is correct

## API Endpoints

- `GET /api/elevenlabs-config` - Returns the API key and agent ID configuration
- `GET /health` - Health check endpoint

## Security Notes

- Never commit your `.env` file to version control
- Keep your ElevenLabs API key and agent ID secure
- Monitor your ElevenLabs usage and billing
- Credentials are only accessible server-side

## Cost Considerations

- ElevenLabs charges per character generated
- Voice conversations can consume credits quickly
- Using existing agent ID reduces setup costs
- Monitor usage through the ElevenLabs dashboard
- Consider setting usage limits for production

## Development vs Production

### Development
- Use the local FastAPI service on port 8001
- Set environment variables in your local .env file

### Production
- Deploy the FastAPI service to your hosting platform
- Set environment variables in your hosting provider
- Update CORS settings for your production domain
- Consider rate limiting and authentication

## Agent Management

You can modify your agent's behavior by:
1. Going to your ElevenLabs dashboard
2. Editing the agent's system prompt
3. Adjusting voice settings
4. Changes take effect immediately without code updates 