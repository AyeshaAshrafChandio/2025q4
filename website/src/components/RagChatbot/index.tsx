import React, { useState, useEffect } from 'react';
import './styles.css';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: Array<{
    document_id: string;
    chapter: string;
    module: string;
    relevance_score: number;
  }>;
}

const RagChatbot: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: 'Hello! I\'m your Physical AI & Humanoid Robotics assistant. Ask me anything about the book content.',
      timestamp: new Date(),
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const [sessionId, setSessionId] = useState<string>('');
  const [isClient, setIsClient] = useState(false);

  useEffect(() => {
    setIsClient(true);

    // Try to get existing session ID from localStorage, or create a new one
    const savedSessionId = localStorage.getItem('ragChatbotSessionId');
    if (savedSessionId) {
      setSessionId(savedSessionId);
    } else {
      const newSessionId = 'session_' + Date.now().toString();
      localStorage.setItem('ragChatbotSessionId', newSessionId);
      setSessionId(newSessionId);
    }
  }, []);

  // Function to create a new session
  const createNewSession = async (): Promise<string> => {
    try {
      const response = await fetch('/api/session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      const newSessionId = data.session_id;
      localStorage.setItem('ragChatbotSessionId', newSessionId);
      return newSessionId;
    } catch (error) {
      console.error('Error creating session:', error);
      // Fallback: create a client-side session ID
      const fallbackSessionId = 'session_' + Date.now().toString();
      localStorage.setItem('ragChatbotSessionId', fallbackSessionId);
      return fallbackSessionId;
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || isLoading || !isClient) return;

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: inputValue,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      // Use existing session ID or create a new one if needed
      const currentSessionId = sessionId || await createNewSession();

      // Call the backend API to get the response
      const response = await fetch('/api/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: inputValue,
          session_id: currentSessionId,
          max_sources: 3
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.answer,
        timestamp: new Date(),
        sources: data.sources || []
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error getting response from backend:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="rag-chatbot-container">
      <div className="rag-chatbot-header">
        <h3>Physical AI Assistant</h3>
        <p>Ask questions about the book content</p>
      </div>

      <div className="rag-chatbot-messages">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`rag-message ${message.role === 'user' ? 'user-message' : 'assistant-message'}`}
          >
            <div className="message-content">
              {message.content}
            </div>
            {message.sources && message.sources.length > 0 && (
              <div className="message-sources">
                <details>
                  <summary>Sources</summary>
                  <ul>
                    {message.sources.map((source, index) => (
                      <li key={index}>
                        <strong>Module:</strong> {source.module} | <strong>Chapter:</strong> {source.chapter}
                      </li>
                    ))}
                  </ul>
                </details>
              </div>
            )}
          </div>
        ))}
        {isLoading && (
          <div className="rag-message assistant-message">
            <div className="message-content">
              <em>Searching the Physical AI book for relevant information...</em>
            </div>
          </div>
        )}
      </div>

      <div className="rag-chatbot-input">
        <textarea
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask a question about the Physical AI book..."
          rows={3}
          disabled={isLoading}
        />
        <button
          onClick={handleSendMessage}
          disabled={!inputValue.trim() || isLoading}
          className="send-button"
        >
          {isLoading ? 'Sending...' : 'Send'}
        </button>
      </div>
    </div>
  );
};

export default RagChatbot;