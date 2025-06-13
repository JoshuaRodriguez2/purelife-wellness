// Joshua's Copilot Chat Interface
class JoshuaCopilot {
    constructor() {
        // Use environment-based API URL
        this.apiUrl = this.getApiUrl();
        this.isOpen = false;
        this.isTyping = false;
        this.sessionId = this.generateSessionId();
        this.isDraggingToggle = false;
        this.init();
    }

    getApiUrl() {
        // Check if we're in production or development
        const hostname = window.location.hostname;
        
        if (hostname === 'localhost' || hostname === '127.0.0.1') {
            // Development environment
            return 'http://localhost:8000';
        } else {
            // Production environment - replace with your actual backend URL
            return 'https://your-backend-url.railway.app';  // Update this!
        }
    }

    generateSessionId() {
        return 'session_' + Math.random().toString(36).substr(2, 9);
    }

    init() {
        this.createChatInterface();
        this.attachEventListeners();
        this.initializeDragAndResize();
        this.addWelcomeMessage();
    }

    createChatInterface() {
        // Create chat toggle button
        const chatToggle = document.createElement('div');
        chatToggle.id = 'chat-toggle';
        chatToggle.innerHTML = `
            <div class="chat-toggle-icon">
                <i class="fas fa-robot"></i>
            </div>
            <div class="chat-toggle-text">Joshua's Copilot</div>
        `;
        document.body.appendChild(chatToggle);

        // Create chat container
        const chatContainer = document.createElement('div');
        chatContainer.id = 'joshua-copilot';
        chatContainer.innerHTML = `
            <!-- Resize Handles -->
            <div class="resize-handle resize-nw"></div>
            <div class="resize-handle resize-ne"></div>
            <div class="resize-handle resize-sw"></div>
            <div class="resize-handle resize-se"></div>
            <div class="resize-handle resize-n"></div>
            <div class="resize-handle resize-s"></div>
            <div class="resize-handle resize-e"></div>
            <div class="resize-handle resize-w"></div>
            
            <div class="chat-header" id="chat-header">
                <div class="chat-header-info">
                    <div class="chat-avatar">
                        <i class="fas fa-robot"></i>
                    </div>
                    <div class="chat-title">
                        <h3>Joshua's Copilot</h3>
                        <p>Ask me about Joshua's experience!</p>
                    </div>
                </div>
                <button class="chat-close" id="chat-close">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="chat-messages" id="chat-messages">
                <!-- Messages will be added here -->
            </div>
            <div class="chat-input-container">
                <div class="chat-input-wrapper">
                    <input type="text" id="chat-input" placeholder="Ask me about Joshua's skills, projects, or experience..." />
                    <button id="chat-send" class="chat-send-btn">
                        <i class="fas fa-paper-plane"></i>
                    </button>
                </div>
                <div class="chat-suggestions">
                    <span class="suggestion-chip" data-message="What are Joshua's main technical skills?">🛠️ Technical Skills</span>
                    <span class="suggestion-chip" data-message="Tell me about Joshua's AI projects">🤖 AI Projects</span>
                    <span class="suggestion-chip" data-message="What is Joshua's experience with LangChain?">🔗 LangChain Experience</span>
                </div>
            </div>
        `;
        document.body.appendChild(chatContainer);
    }

    attachEventListeners() {
        const chatToggle = document.getElementById('chat-toggle');
        const chatClose = document.getElementById('chat-close');
        const chatInput = document.getElementById('chat-input');
        const chatSend = document.getElementById('chat-send');
        const suggestions = document.querySelectorAll('.suggestion-chip');

        // Handle click separately from drag
        let clickTimeout;
        chatToggle.addEventListener('mousedown', (e) => {
            // Set a timeout to handle click if no drag occurs
            clickTimeout = setTimeout(() => {
                // This will be cleared if dragging starts
            }, 150);
        });
        
        chatToggle.addEventListener('click', (e) => {
            // This should only fire for actual clicks, not after drags
            if (!this.isDraggingToggle) {
                this.toggleChat();
            }
            e.preventDefault();
        });
        chatClose.addEventListener('click', () => this.closeChat());
        chatSend.addEventListener('click', () => this.sendMessage());
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });

        suggestions.forEach(chip => {
            chip.addEventListener('click', () => {
                const message = chip.getAttribute('data-message');
                chatInput.value = message;
                this.sendMessage();
            });
        });

        // Initialize toggle button drag
        this.initializeToggleDrag();
    }

    toggleChat() {
        const chatContainer = document.getElementById('joshua-copilot');
        const chatToggle = document.getElementById('chat-toggle');
        
        if (this.isOpen) {
            this.closeChat();
        } else {
            this.openChat();
        }
    }

    openChat() {
        const chatContainer = document.getElementById('joshua-copilot');
        const chatToggle = document.getElementById('chat-toggle');
        
        // Reset chat to default size every time it opens
        this.resetChatToDefaultSize();
        
        // Position chat relative to toggle button
        this.positionChatRelativeToToggle();
        
        chatContainer.classList.add('open');
        chatToggle.classList.add('hidden');
        this.isOpen = true;
        
        // Focus on input
        setTimeout(() => {
            document.getElementById('chat-input').focus();
        }, 300);
    }

    closeChat() {
        const chatContainer = document.getElementById('joshua-copilot');
        const chatToggle = document.getElementById('chat-toggle');
        
        chatContainer.classList.remove('open');
        chatToggle.classList.remove('hidden');
        this.isOpen = false;
    }

    addWelcomeMessage() {
        const welcomeMessage = `
            👋 Hi! I'm Joshua's Copilot, your AI assistant for learning about Joshua Rodriguez.`;
        this.addMessage(welcomeMessage, 'bot');
    }

    async sendMessage() {
        const chatInput = document.getElementById('chat-input');
        const message = chatInput.value.trim();
        
        if (!message || this.isTyping) return;
        
        // Clear input and add user message
        chatInput.value = '';
        this.addMessage(message, 'user');
        
        // Show typing indicator
        this.showTypingIndicator();
        
        try {
            // Use streaming endpoint
            await this.streamResponse(message);
        } catch (error) {
            console.error('Error:', error);
            this.hideTypingIndicator();
            this.addMessage("I'm having trouble connecting to my knowledge base right now. Please try again in a moment!", 'bot');
        }
    }

    async streamResponse(message) {
        this.isTyping = true;
        console.log('🚀 Starting stream for message:', message);
        
        try {
            // Hide typing indicator and prepare for streaming
            this.hideTypingIndicator();
            
            // Create a new message element for streaming
            const botMessageId = this.createStreamingMessage();
            console.log('💬 Created streaming message with ID:', botMessageId);
            
            // Create EventSource for Server-Sent Events (better than fetch for SSE)
            const eventSource = new EventSource(`${this.apiUrl}/chat/stream?message=${encodeURIComponent(message)}&session_id=${this.sessionId}`);
            
            let tokenCount = 0;
            
            eventSource.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    console.log('📦 Received data:', data);
                    
                    if (data.type === 'token') {
                        tokenCount++;
                        // Add token to streaming message
                        console.log('🔤 Token received:', data.content);
                        this.appendToStreamingMessage(botMessageId, data.content);
                    } else if (data.type === 'complete') {
                        // Streaming complete
                        console.log('🏁 Stream completed. Total tokens:', tokenCount);
                        this.finalizeStreamingMessage(botMessageId);
                        eventSource.close();
                    } else if (data.type === 'error') {
                        // Handle error
                        console.error('❌ Stream error:', data.content);
                        this.appendToStreamingMessage(botMessageId, data.content);
                        this.finalizeStreamingMessage(botMessageId);
                        eventSource.close();
                    }
                } catch (e) {
                    console.warn('⚠️ Failed to parse SSE data:', event.data);
                }
            };
            
            eventSource.onerror = (error) => {
                console.error('💥 EventSource error:', error);
                eventSource.close();
                this.finalizeStreamingMessage(botMessageId);
                throw new Error('Streaming connection failed');
            };
            
            // Wait for completion or error
            return new Promise((resolve, reject) => {
                eventSource.addEventListener('message', (event) => {
                    try {
                        const data = JSON.parse(event.data);
                        if (data.type === 'complete' || data.type === 'error') {
                            eventSource.close();
                            resolve();
                        }
                    } catch (e) {
                        // Continue processing
                    }
                });
                
                eventSource.onerror = () => {
                    eventSource.close();
                    reject(new Error('Stream failed'));
                };
            });
            
        } catch (error) {
            console.error('💥 Streaming error:', error);
            throw error;
        } finally {
            this.isTyping = false;
        }
    }

    createStreamingMessage() {
        const messagesContainer = document.getElementById('chat-messages');
        const messageId = 'streaming-message-' + Date.now();
        
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot-message streaming';
        messageDiv.id = messageId;
        messageDiv.innerHTML = `
            <div class="message-content">
                <div class="message-text"></div>
                <div class="message-timestamp">${new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</div>
            </div>
        `;
        
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        return messageId;
    }

    appendToStreamingMessage(messageId, content) {
        const messageElement = document.getElementById(messageId);
        if (messageElement) {
            const messageText = messageElement.querySelector('.message-text');
            messageText.textContent += content;
            
            // Auto-scroll to keep up with streaming
            const messagesContainer = document.getElementById('chat-messages');
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }
    }

    finalizeStreamingMessage(messageId) {
        const messageElement = document.getElementById(messageId);
        if (messageElement) {
            messageElement.classList.remove('streaming');
            // Add any final styling or cleanup here
        }
    }

    addMessage(text, sender, sources = []) {
        const messagesContainer = document.getElementById('chat-messages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;
        
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        messageContent.textContent = text;
        
        messageDiv.appendChild(messageContent);
        
        // Add sources if available
        if (sources && sources.length > 0) {
            const sourcesDiv = document.createElement('div');
            sourcesDiv.className = 'message-sources';
            sourcesDiv.innerHTML = `
                <small>📚 Sources: ${sources.join(', ')}</small>
            `;
            messageDiv.appendChild(sourcesDiv);
        }
        
        // Add timestamp
        const timestamp = document.createElement('div');
        timestamp.className = 'message-timestamp';
        timestamp.textContent = new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
        messageDiv.appendChild(timestamp);
        
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    showTypingIndicator() {
        this.isTyping = true;
        const messagesContainer = document.getElementById('chat-messages');
        const typingDiv = document.createElement('div');
        typingDiv.id = 'typing-indicator';
        typingDiv.className = 'message bot-message typing';
        typingDiv.innerHTML = `
            <div class="message-content">
                <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        `;
        messagesContainer.appendChild(typingDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    hideTypingIndicator() {
        this.isTyping = false;
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    initializeDragAndResize() {
        const chatContainer = document.getElementById('joshua-copilot');
        const chatHeader = document.getElementById('chat-header');
        
        // Drag functionality
        let isDragging = false;
        let dragOffset = { x: 0, y: 0 };
        
        chatHeader.addEventListener('mousedown', (e) => {
            if (e.target.closest('.chat-close') || e.target.closest('.resize-handle')) return;
            
            isDragging = true;
            chatContainer.classList.add('dragging');
            
            const rect = chatContainer.getBoundingClientRect();
            dragOffset.x = e.clientX - rect.left;
            dragOffset.y = e.clientY - rect.top;
            
            document.addEventListener('mousemove', handleDrag);
            document.addEventListener('mouseup', stopDrag);
            e.preventDefault();
        });
        
        const handleDrag = (e) => {
            if (!isDragging) return;
            
            let newX = e.clientX - dragOffset.x;
            let newY = e.clientY - dragOffset.y;
            
            // Constrain to viewport
            const maxX = window.innerWidth - chatContainer.offsetWidth;
            const maxY = window.innerHeight - chatContainer.offsetHeight;
            
            newX = Math.max(0, Math.min(newX, maxX));
            newY = Math.max(0, Math.min(newY, maxY));
            
            chatContainer.style.left = newX + 'px';
            chatContainer.style.top = newY + 'px';
            chatContainer.style.right = 'auto';
            chatContainer.style.bottom = 'auto';
        };
        
        const stopDrag = () => {
            isDragging = false;
            chatContainer.classList.remove('dragging');
            document.removeEventListener('mousemove', handleDrag);
            document.removeEventListener('mouseup', stopDrag);
        };
        
        // Resize functionality
        let isResizing = false;
        let resizeType = '';
        let startSize = { width: 0, height: 0 };
        let startPos = { x: 0, y: 0 };
        let containerRect = {};
        
        const resizeHandles = chatContainer.querySelectorAll('.resize-handle');
        resizeHandles.forEach(handle => {
            handle.addEventListener('mousedown', (e) => {
                isResizing = true;
                // Get the resize direction from the class name
                const classes = handle.className.split(' ');
                resizeType = classes.find(cls => cls.startsWith('resize-') && cls !== 'resize-handle');
                
                chatContainer.classList.add('resizing');
                
                containerRect = chatContainer.getBoundingClientRect();
                startSize.width = containerRect.width;
                startSize.height = containerRect.height;
                startPos.x = e.clientX;
                startPos.y = e.clientY;
                
                document.addEventListener('mousemove', handleResize);
                document.addEventListener('mouseup', stopResize);
                e.preventDefault();
                e.stopPropagation();
            });
        });
        
        const handleResize = (e) => {
            if (!isResizing) return;
            
            const deltaX = e.clientX - startPos.x;
            const deltaY = e.clientY - startPos.y;
            
            let newWidth = startSize.width;
            let newHeight = startSize.height;
            let newLeft = containerRect.left;
            let newTop = containerRect.top;
            
            // Handle different resize directions
            switch(resizeType) {
                case 'resize-se':
                    newWidth = startSize.width + deltaX;
                    newHeight = startSize.height + deltaY;
                    break;
                case 'resize-sw':
                    newWidth = startSize.width - deltaX;
                    newHeight = startSize.height + deltaY;
                    newLeft = containerRect.left + deltaX;
                    break;
                case 'resize-ne':
                    newWidth = startSize.width + deltaX;
                    newHeight = startSize.height - deltaY;
                    newTop = containerRect.top + deltaY;
                    break;
                case 'resize-nw':
                    newWidth = startSize.width - deltaX;
                    newHeight = startSize.height - deltaY;
                    newLeft = containerRect.left + deltaX;
                    newTop = containerRect.top + deltaY;
                    break;
                case 'resize-e':
                    newWidth = startSize.width + deltaX;
                    break;
                case 'resize-w':
                    newWidth = startSize.width - deltaX;
                    newLeft = containerRect.left + deltaX;
                    break;
                case 'resize-n':
                    newHeight = startSize.height - deltaY;
                    newTop = containerRect.top + deltaY;
                    break;
                case 'resize-s':
                    newHeight = startSize.height + deltaY;
                    break;
                default:
                    console.warn('Unknown resize type:', resizeType);
                    return;
            }
            
            // Apply size constraints
            const minWidth = 320;
            const minHeight = 400;
            const maxWidth = window.innerWidth * 0.9;
            const maxHeight = window.innerHeight * 0.9;
            
            newWidth = Math.max(minWidth, Math.min(newWidth, maxWidth));
            newHeight = Math.max(minHeight, Math.min(newHeight, maxHeight));
            
            // Adjust position if constrained by minimum size
            if (newWidth === minWidth && (resizeType.includes('w'))) {
                newLeft = containerRect.right - minWidth;
            }
            if (newHeight === minHeight && (resizeType.includes('n'))) {
                newTop = containerRect.bottom - minHeight;
            }
            
            // Constrain position to viewport
            newLeft = Math.max(0, Math.min(newLeft, window.innerWidth - newWidth));
            newTop = Math.max(0, Math.min(newTop, window.innerHeight - newHeight));
            
            // Apply new dimensions and position
            chatContainer.style.width = newWidth + 'px';
            chatContainer.style.height = newHeight + 'px';
            chatContainer.style.left = newLeft + 'px';
            chatContainer.style.top = newTop + 'px';
            chatContainer.style.right = 'auto';
            chatContainer.style.bottom = 'auto';
        };
        
        const stopResize = () => {
            isResizing = false;
            resizeType = '';
            chatContainer.classList.remove('resizing');
            document.removeEventListener('mousemove', handleResize);
            document.removeEventListener('mouseup', stopResize);
        };
        
        // No state persistence - toggle always resets to default position
    }
    
    // Removed chat state saving - we always reset to default size
    // and use smart positioning based on toggle location

    initializeToggleDrag() {
        const chatToggle = document.getElementById('chat-toggle');
        let dragOffset = { x: 0, y: 0 };
        let startPos = { x: 0, y: 0 };
        let dragThreshold = 5; // pixels
        
        chatToggle.addEventListener('mousedown', (e) => {
            this.isDraggingToggle = false;
            
            const rect = chatToggle.getBoundingClientRect();
            dragOffset.x = e.clientX - rect.left;
            dragOffset.y = e.clientY - rect.top;
            startPos.x = e.clientX;
            startPos.y = e.clientY;
            
            document.addEventListener('mousemove', handleToggleDrag);
            document.addEventListener('mouseup', stopToggleDrag);
            e.preventDefault();
        });
        
        const handleToggleDrag = (e) => {
            const deltaX = Math.abs(e.clientX - startPos.x);
            const deltaY = Math.abs(e.clientY - startPos.y);
            
            // Only start dragging if moved beyond threshold
            if (deltaX > dragThreshold || deltaY > dragThreshold) {
                if (!this.isDraggingToggle) {
                    this.isDraggingToggle = true;
                    chatToggle.classList.add('dragging');
                }
                
                let newX = e.clientX - dragOffset.x;
                let newY = e.clientY - dragOffset.y;
                
                // Constrain to viewport
                const maxX = window.innerWidth - chatToggle.offsetWidth;
                const maxY = window.innerHeight - chatToggle.offsetHeight;
                
                newX = Math.max(0, Math.min(newX, maxX));
                newY = Math.max(0, Math.min(newY, maxY));
                
                chatToggle.style.left = newX + 'px';
                chatToggle.style.top = newY + 'px';
                chatToggle.style.right = 'auto';
                chatToggle.style.bottom = 'auto';
            }
        };
        
        const stopToggleDrag = (e) => {
            document.removeEventListener('mousemove', handleToggleDrag);
            document.removeEventListener('mouseup', stopToggleDrag);
            
            if (this.isDraggingToggle) {
                chatToggle.classList.remove('dragging');
                // No state saving - position resets on refresh
                
                // Prevent click for a short time after drag
                setTimeout(() => {
                    this.isDraggingToggle = false;
                }, 100);
            } else {
                // Not dragging, allow click
                this.isDraggingToggle = false;
            }
        };
    }
    
    // Removed toggle state persistence - always starts at default position (bottom-right)
    
    resetChatToDefaultSize() {
        const chatContainer = document.getElementById('joshua-copilot');
        if (!chatContainer) return;
        
        // Reset to default size
        chatContainer.style.width = '380px';
        chatContainer.style.height = '500px';
    }
    
    positionChatRelativeToToggle() {
        const chatContainer = document.getElementById('joshua-copilot');
        
        if (!chatContainer) return;
        
        // Always position chat in bottom-right corner
        chatContainer.style.left = 'auto';
        chatContainer.style.top = 'auto';
        chatContainer.style.right = '20px';
        chatContainer.style.bottom = '20px';
    }
}

// Initialize Joshua's Copilot when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new JoshuaCopilot();
}); 