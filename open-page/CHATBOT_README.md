# 🤖 Joshua's Copilot - AI Portfolio Assistant

An intelligent chatbot powered by **LangChain** and **LangGraph** that allows visitors to ask questions about Joshua Rodriguez's experience, projects, and expertise in Agentic AI development.

## ✨ Features

- **🧠 RAG-Powered**: Uses Retrieval-Augmented Generation with your resume/experience PDF
- **🔄 LangGraph Workflow**: Sophisticated multi-step processing using LangGraph
- **💬 Natural Conversations**: Friendly, professional chat interface
- **📱 Responsive Design**: Works beautifully on desktop and mobile
- **🌙 Dark Mode**: Seamlessly integrates with your portfolio's theme
- **⚡ Real-time**: Instant responses with typing indicators
- **📚 Source Citations**: Shows which parts of your knowledge base were used

## 🏗️ Architecture

```
Frontend (JavaScript) → FastAPI Backend → LangGraph Workflow
                                            ↓
                     PDF Knowledge Base → ChromaDB Vector Store
                                            ↓
                                      OpenAI LLM + Embeddings
```

### LangGraph Workflow:
1. **Retrieve Context**: Search your knowledge base for relevant information
2. **Generate Answer**: Use LLM with retrieved context to create personalized responses

## 🚀 Quick Setup

### 1. Install Dependencies
```bash
cd chatbot
pip install -r requirements.txt
```

### 2. Add Your OpenAI API Key
Create a `.env` file in the `chatbot` directory:
```bash
OPENAI_API_KEY=your_openai_api_key_here
CHAT_MODEL=gpt-4
EMBEDDING_MODEL=text-embedding-ada-002
MAX_TOKENS=500
```

### 3. Add Your Resume/Experience PDF
Replace `joshua_resume.pdf` with your actual resume, project descriptions, and experience details. The chatbot will use this content to answer questions about you.

### 4. Start the Backend
```bash
cd chatbot
python run_chatbot.py
```
Or manually:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Open Your Portfolio
Open `index.html` in your browser, and you'll see the "Joshua's Copilot" chat button in the bottom-right corner!

## 📋 File Structure

```
📁 Portfolio Root/
├── 📄 index.html                 # Main portfolio (includes chatbot)
├── 📄 styles.css                # Portfolio styles
├── 📄 script.js                 # Portfolio functionality
├── 📄 chatbot.css               # Chat interface styles
├── 📄 chatbot.js                # Chat frontend logic
├── 📄 joshua_resume.pdf         # Your knowledge base (REPLACE THIS!)
├── 📄 CHATBOT_README.md         # This file
└── 📁 chatbot/
    ├── 📄 app.py               # FastAPI backend
    ├── 📄 requirements.txt     # Python dependencies
    ├── 📄 run_chatbot.py       # Setup script
    └── 📁 chroma_db/           # Vector database (auto-created)
```

## 🔧 Customization

### Modify the Chatbot Personality
Edit the prompt in `chatbot/app.py`:
```python
rag_prompt = ChatPromptTemplate.from_template("""
You are Joshua's Copilot, an AI assistant that helps visitors learn about Joshua Rodriguez.
[Customize this prompt to match your personality and style]
""")
```

### Change the Chat Interface
- **Colors**: Modify CSS variables in `chatbot.css`
- **Position**: Adjust the `bottom` and `right` properties for the chat toggle
- **Size**: Change the `width` and `height` of `#joshua-copilot`

### Add More Knowledge Sources
In `chatbot/app.py`, you can add more document loaders:
```python
# Add web scraping, databases, or other sources
from langchain_community.document_loaders import WebBaseLoader, CSVLoader

# Example: Load from your LinkedIn, GitHub, etc.
web_loader = WebBaseLoader("https://linkedin.com/in/your-profile")
additional_docs = web_loader.load()
```

### Switch LLM Providers
Replace OpenAI with other providers:
```python
# For Claude
from langchain_anthropic import ChatAnthropic
llm = ChatAnthropic(model="claude-3-sonnet-20240229")

# For local models
from langchain_community.llms import Ollama
llm = Ollama(model="llama2")
```

## 🎯 Suggested Questions for Testing

Once your chatbot is running, try these questions:

- "What are Joshua's main technical skills?"
- "Tell me about Joshua's experience with LangChain"
- "What AI projects has Joshua worked on?"
- "How does Joshua approach multi-agent systems?"
- "What's Joshua's background in agentic AI?"

## 🛠️ Troubleshooting

### Common Issues:

**❌ "Module not found" errors**
```bash
pip install -r requirements.txt
```

**❌ "OpenAI API key not found"**
- Make sure your `.env` file is in the `chatbot` directory
- Check that your API key is valid and has credits

**❌ "PDF not loading"**
- Ensure `joshua_resume.pdf` exists in the root directory
- The file should be a readable PDF with text content

**❌ "CORS errors in browser"**
- Make sure the backend is running on port 8000
- The frontend automatically handles CORS for localhost

**❌ "Chat not responding"**
- Check browser console for JavaScript errors
- Ensure the backend API is accessible at `http://localhost:8000`

### Debug Mode:
Run with debug logging:
```bash
cd chatbot
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
import uvicorn
uvicorn.run('app:app', host='0.0.0.0', port=8000, log_level='debug')
"
```

## 🔒 Security Notes

- **API Keys**: Never commit your `.env` file to version control
- **CORS**: In production, update the CORS settings in `app.py` to only allow your domain
- **Rate Limiting**: Consider adding rate limiting for production use

## 📈 Production Deployment

### Deploy Backend:
- **Heroku**: `git push heroku main`
- **Railway**: Connect your GitHub repo
- **DigitalOcean App Platform**: Deploy from GitHub
- **AWS/GCP**: Use Docker containers

### Update Frontend:
Change the API URL in `chatbot.js`:
```javascript
this.apiUrl = 'https://your-backend-domain.com';
```

## 🤝 Contributing

Feel free to enhance the chatbot with:
- Better conversation memory
- Multi-language support
- Voice input/output
- Integration with calendar/scheduling
- Advanced analytics

## 📄 License

This chatbot system is part of your portfolio and can be customized freely for your personal use.

---

**Happy chatting!** 🚀 Your visitors will love learning about you through Joshua's Copilot! 