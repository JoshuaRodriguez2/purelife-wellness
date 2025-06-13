#!/usr/bin/env python3
"""
Joshua's Copilot - Setup and Run Script
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all required packages are installed"""
    try:
        import fastapi
        import langchain
        import langgraph
        import chromadb
        print("✅ All requirements are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing requirement: {e}")
        return False

def install_requirements():
    """Install required packages"""
    print("📦 Installing requirements...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install requirements")
        return False

def setup_environment():
    """Setup environment variables"""
    env_file = Path(".env")
    if not env_file.exists():
        print("⚙️ Creating .env file...")
        with open(".env", "w") as f:
            f.write("# Joshua's Copilot Environment Variables\n")
            f.write("# Add your Anthropic API key here:\n")
            f.write("ANTHROPIC_API_KEY=your_anthropic_api_key_here\n")
            f.write("\n# Optional: Adjust these settings\n")
            f.write("CHAT_MODEL=claude-3-5-sonnet-20241022\n")
            f.write("ENV=development\n")
        
        print("📝 Created .env file. Please add your Anthropic API key!")
        print("   Edit the .env file and replace 'your_anthropic_api_key_here' with your actual API key")
        return False
    return True

def run_server():
    """Run the FastAPI server"""
    print("🚀 Starting Joshua's Copilot server...")
    print("📖 The chatbot will use the PDF: ../joshua_resume.pdf")
    print("🌐 Server will be available at: http://localhost:8000")
    print("💬 Your portfolio with chat will be available at: http://localhost:3000 (if serving HTML)")
    print("\n" + "="*50)
    
    try:
        import uvicorn
        uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
    except KeyboardInterrupt:
        print("\n👋 Joshua's Copilot server stopped")
    except Exception as e:
        print(f"❌ Error running server: {e}")

def main():
    print("🤖 Joshua's Copilot Setup")
    print("="*30)
    
    # Check if requirements are installed
    if not check_requirements():
        print("\n📦 Installing missing requirements...")
        if not install_requirements():
            print("❌ Setup failed. Please install requirements manually:")
            print("   pip install -r requirements.txt")
            return
    
    # Setup environment
    if not setup_environment():
        return
    
    # Check for PDF
    pdf_path = Path("../joshua_resume.pdf")
    if pdf_path.exists():
        print(f"✅ Found resume PDF: {pdf_path}")
    else:
        print(f"⚠️ Resume PDF not found at: {pdf_path}")
        print("   The chatbot will use fallback knowledge until you add your PDF")
    
    print("\n🎯 Setup complete! Starting server...")
    run_server()

if __name__ == "__main__":
    main() 