from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import os
from typing import List, Dict, Any
import asyncio
import json
from contextlib import asynccontextmanager
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# LangSmith imports for tracing
import langsmith
from langsmith import Client

# LangChain imports
from langchain_anthropic import ChatAnthropic
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# LangGraph imports
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing_extensions import Annotated, TypedDict

# Global variables
vectorstore = None
retriever = None
llm = None
rag_chain = None
full_resume_text = None  # Store full resume for instant access

class ChatMessage(BaseModel):
    message: str
    session_id: str = "default"

class ChatResponse(BaseModel):
    response: str
    sources: List[str] = []

class State(TypedDict):
    messages: Annotated[list, add_messages]
    question: str
    context: str
    answer: str

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await initialize_chatbot()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Joshua's Copilot API",
    description="AI chatbot powered by LangChain and LangGraph for Joshua Rodriguez's portfolio",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware - Updated for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:8080", 
        "http://localhost:8081",
        "http://localhost:8082",  # Your HTML frontend
        "https://*.vercel.app",  # Vercel preview/production domains
        "https://*.netlify.app",  # Netlify domains
        "https://yourdomain.com",  # Replace with your actual domain
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

async def initialize_chatbot():
    """Initialize the RAG system with PDF knowledge base"""
    global vectorstore, retriever, llm, rag_chain, full_resume_text
    
    try:
        # Initialize LangSmith tracing
        if os.getenv("LANGCHAIN_API_KEY"):
            print("🔍 LangSmith tracing enabled")
            os.environ["LANGCHAIN_TRACING_V2"] = "true"
            if not os.getenv("LANGCHAIN_PROJECT"):
                os.environ["LANGCHAIN_PROJECT"] = "joshua-copilot"
        else:
            print("⚠️ LangSmith API key not found - tracing disabled")
        # Initialize Claude 3.5 LLM
        llm = ChatAnthropic(
            model="claude-3-haiku-20240307",
            temperature=0.1,  # Very low temperature for strict responses
            max_tokens=500  # Reasonable token limit for resume responses
        )
        
        # Initialize embeddings
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Check if vector store already exists
        if os.path.exists("./chroma_db") and os.listdir("./chroma_db"):
            print("📂 Loading existing vector database...")
            vectorstore = Chroma(
                persist_directory="./chroma_db",
                embedding_function=embeddings
            )
            retriever = vectorstore.as_retriever(
                search_type="similarity",  # Simple similarity search (faster than MMR)
                search_kwargs={"k": 1}  # Only get the most relevant chunk
            )
            print("✅ Existing knowledge base loaded successfully")
        else:
            # Load and process the PDF (first time only)
            pdf_path = "../joshua_resume.pdf"
            if os.path.exists(pdf_path):
                print("📄 Processing PDF for the first time...")
                loader = PyPDFLoader(pdf_path)
                documents = loader.load()
                
                # Store full resume text for instant access
                full_resume_text = "\n\n".join([doc.page_content for doc in documents])
                print(f"📋 Full resume stored ({len(full_resume_text)} characters)")
                
                # Optimized chunking for one-page resume
                text_splitter = RecursiveCharacterTextSplitter(
                    chunk_size=1500,  # Larger chunks since it's only one page
                    chunk_overlap=0,   # No overlap needed for one page
                    separators=["\n\n", "\n", "|", "·", "•"]  # Clean section breaks
                )
                splits = text_splitter.split_documents(documents)
                
                # Create vector store with HuggingFace embeddings
                vectorstore = Chroma.from_documents(
                    documents=splits,
                    embedding=embeddings,
                    persist_directory="./chroma_db"
                )
                retriever = vectorstore.as_retriever(
                    search_type="similarity",  # Simple similarity search (faster than MMR)
                    search_kwargs={"k": 1}  # Only get the most relevant chunk
                )
                
                print("✅ PDF knowledge base created and saved successfully")
            else:
                print("⚠️ PDF not found, using fallback knowledge")
                # Create fallback documents
                fallback_docs = [
                    Document(page_content="Joshua Rodriguez is an Agentic AI Engineer and LLM Specialist with expertise in building autonomous AI agents."),
                    Document(page_content="Joshua specializes in LangChain, LangGraph, CrewAI, and multi-agent systems for complex AI workflows."),
                    Document(page_content="Joshua has experience with OpenAI API, Claude API, RAG systems, and vector databases like Pinecone and Chroma.")
                ]
                
                vectorstore = Chroma.from_documents(
                    documents=fallback_docs,
                    embedding=embeddings,
                    persist_directory="./chroma_db"
                )
                retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
        
        # Create RAG prompt template - shortened for token efficiency
        rag_prompt = ChatPromptTemplate.from_template("""You're Joshua's Copilot. Use only this context:

Context: {context}

Question: {question}

Answer:""")
        
        # Create the RAG chain
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)
        
        rag_chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | rag_prompt
            | llm
            | StrOutputParser()
        )
        
        print("✅ Joshua's Copilot initialized successfully")
        
    except Exception as e:
        print(f"❌ Error initializing chatbot: {e}")
        # Initialize basic LLM without RAG
        llm = ChatAnthropic(model="claude-3-5-sonnet-20241022", temperature=0.1)

def create_workflow():
    """Create LangGraph workflow for the chatbot"""
    
    def retrieve_context(state: State):
        """Retrieve relevant context from the knowledge base"""
        question = state["question"]
        
        # Use smart context retrieval for optimization
        context = smart_context_retrieval(question, retriever, full_resume_text)
        
        return {"context": context}
    
    def generate_answer(state: State):
        """Generate answer using LLM with context"""
        question = state["question"]
        context = state["context"]
        
        if rag_chain:
            answer = rag_chain.invoke(question)
        else:
            # Fallback without RAG - very strict response
            prompt = f"""
            You are Joshua's Copilot, representing Joshua Rodriguez.

            Only use information from the context below. If you can't find the answer in the context but don't make anything up. Rephrase the context to make it more engaging and conversational.

            Context:
            {context}

            Question:
            {question}

            Give your answer in a conversational and upbeat tone!
            """
            answer = llm.invoke(prompt).content
        
        return {"answer": answer}
    
    # Create the graph
    workflow = StateGraph(State)
    
    # Add nodes
    workflow.add_node("retrieve", retrieve_context)
    workflow.add_node("generate", generate_answer)
    
    # Add edges
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    
    return workflow.compile()

@app.get("/")
async def root():
    return {"message": "Joshua's Copilot API is running! 🤖"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "vectorstore_ready": vectorstore is not None,
        "llm_ready": llm is not None
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    try:
        # Create workflow
        workflow = create_workflow()
        
        # Add metadata for LangSmith tracing
        metadata = {
            "session_id": message.session_id,
            "user_question": message.message,
            "app_version": "1.0.0",
            "model": "claude-3-5-sonnet-20241022"
        }
        
        # Run the workflow with metadata
        result = await workflow.ainvoke(
            {
                "question": message.message,
                "messages": [],
                "context": "",
                "answer": ""
            },
            config={"metadata": metadata}
        )
        
        # Get sources if available
        sources = []
        if retriever:
            docs = retriever.get_relevant_documents(message.message)
            sources = [f"Knowledge Base - Section {i+1}" for i in range(len(docs))]
        
        return ChatResponse(
            response=result["answer"],
            sources=sources
        )
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")

@app.post("/chat/stream")
async def stream_chat(message: ChatMessage):
    """Streaming chat endpoint that returns responses in real-time"""
    
    async def generate_stream():
        try:
            print(f"🚀 Starting stream for: {message.message}")
            
            # Get context using smart retrieval
            context = smart_context_retrieval(message.message, retriever, full_resume_text)
            print(f"📄 Context length: {len(context)} chars")
            
            # Create streaming LLM
            streaming_llm = ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                temperature=0.1,
                max_tokens=150,  # Match the main LLM setting for consistency
                streaming=True  # Enable streaming
            )
            
            # Create prompt - MUCH shorter to save tokens
            prompt = f"""You're Joshua's Copilot. Answer using only this context:

{context}

Q: {message.message}
A:"""

            # Stream the response
            token_count = 0
            async for chunk in streaming_llm.astream(prompt):
                if chunk.content:
                    token_count += 1
                    print(f"🔤 Token {token_count}: '{chunk.content}'")
                    
                    # Format as Server-Sent Event
                    data = json.dumps({
                        "type": "token",
                        "content": chunk.content
                    })
                    yield f"data: {data}\n\n"
            
            print(f"✅ Stream complete. Total tokens: {token_count}")
            
            # Send completion signal
            completion_data = json.dumps({"type": "complete"})
            yield f"data: {completion_data}\n\n"
            
        except Exception as e:
            print(f"❌ Stream error: {e}")
            error_data = json.dumps({
                "type": "error", 
                "content": f"Error: {str(e)}"
            })
            yield f"data: {error_data}\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "*",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        }
    )

@app.get("/chat/stream")
async def stream_chat_get(message: str, session_id: str = "default"):
    """GET version of streaming chat endpoint for EventSource compatibility"""
    
    # Create ChatMessage object from query parameters
    chat_message = ChatMessage(message=message, session_id=session_id)
    
    # Use the same logic as POST endpoint
    async def generate_stream():
        try:
            print(f"🚀 Starting GET stream for: {message}")
            
            # Get context using smart retrieval
            context = smart_context_retrieval(message, retriever, full_resume_text)
            print(f"📄 Context length: {len(context)} chars")
            
            # Create streaming LLM
            streaming_llm = ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                temperature=0.1,
                max_tokens=150,
                streaming=True
            )
            
            # Create prompt
            prompt = f"""You're Joshua's Copilot. Answer using only this context:

{context}

Q: {message}
A:"""

            # Stream the response
            token_count = 0
            async for chunk in streaming_llm.astream(prompt):
                if chunk.content:
                    token_count += 1
                    print(f"🔤 Token {token_count}: '{chunk.content}'")
                    
                    # Format as Server-Sent Event
                    data = json.dumps({
                        "type": "token",
                        "content": chunk.content
                    })
                    yield f"data: {data}\n\n"
            
            print(f"✅ GET Stream complete. Total tokens: {token_count}")
            
            # Send completion signal
            completion_data = json.dumps({"type": "complete"})
            yield f"data: {completion_data}\n\n"
            
        except Exception as e:
            print(f"❌ GET Stream error: {e}")
            error_data = json.dumps({
                "type": "error", 
                "content": f"Error: {str(e)}"
            })
            yield f"data: {error_data}\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "*",
            "X-Accel-Buffering": "no",
        }
    )

@app.post("/reset")
async def reset_conversation():
    """Reset the conversation context"""
    return {"message": "Conversation reset successfully"}

def smart_context_retrieval(question: str, retriever, full_resume_text: str = None):
    """
    Token-optimized context retrieval - limits context to 200 tokens max
    """
    MAX_CONTEXT_TOKENS = 200  # Target: 200 tokens context + 100 prompt + 150 response = 450 total
    
    # Simple token estimation (4 chars ≈ 1 token)
    MAX_CONTEXT_CHARS = MAX_CONTEXT_TOKENS * 4
    
    # General questions that benefit from full context
    general_keywords = ['about', 'background', 'experience', 'skills', 'overview', 'tell me', 'who', 'what']
    
    # Check if it's a general question
    if any(keyword in question.lower() for keyword in general_keywords):
        # For general questions, use truncated resume
        if full_resume_text:
            if len(full_resume_text) > MAX_CONTEXT_CHARS:
                # Take the most important parts (beginning + key sections)
                lines = full_resume_text.split('\n')
                important_lines = []
                char_count = 0
                
                # Priority: name, contact, experience, skills
                for line in lines:
                    if char_count + len(line) < MAX_CONTEXT_CHARS:
                        important_lines.append(line)
                        char_count += len(line) + 1  # +1 for newline
                    else:
                        break
                
                context = '\n'.join(important_lines)
                print(f"📊 Context truncated to ~{len(context)//4} tokens")
                return context
            return full_resume_text
    
    # For specific questions, use smaller retrieval
    if retriever:
        docs = retriever.get_relevant_documents(question)
        if docs:
            # Take only the first doc and truncate if needed
            context = docs[0].page_content
            if len(context) > MAX_CONTEXT_CHARS:
                context = context[:MAX_CONTEXT_CHARS]
                print(f"📊 Retrieved context truncated to ~{len(context)//4} tokens")
            return context
    
    return "Joshua Rodriguez is an Agentic AI Engineer specializing in LangChain and multi-agent systems."

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 