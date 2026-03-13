import { useState, useRef, useEffect } from 'react';
import axios from 'axios';

function ChatInterface({ pdfLoaded }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async () => {
    const question = input.trim();
    if (!question || loading) return;

    setInput('');
    setMessages((prev) => [...prev, { role: 'user', content: question }]);
    setLoading(true);

    try {
      const res = await axios.post('/api/ask', { question });
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: res.data.answer,
          sources: res.data.sources,
        },
      ]);
    } catch (err) {
      const detail = err.response?.data?.detail || 'Failed to get answer.';
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Error: ${detail}`, isError: true },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="chat-card">
      <div className="chat-header">
        <h2>💬 Ask Questions</h2>
        <span className={`chat-status ${pdfLoaded ? 'ready' : ''}`}>
          {pdfLoaded ? '● PDF Ready' : '○ No PDF'}
        </span>
      </div>

      <div className="messages">
        {messages.length === 0 && !loading ? (
          <div className="messages-empty">
            <div className="empty-icon">🤖</div>
            <p>
              Upload a PDF and ask me anything about it!
              <br />
              I'll find the relevant sections and answer your questions.
            </p>
          </div>
        ) : (
          messages.map((msg, i) => (
            <Message key={i} message={msg} />
          ))
        )}
        {loading && (
          <div className="message assistant loading">
            <div className="message-label">AI</div>
            <div className="message-bubble">
              <div className="typing-dots">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-area">
        <div className="chat-input-row">
          <input
            className="chat-input"
            placeholder={
              pdfLoaded
                ? 'Ask a question about the PDF...'
                : 'Upload a PDF first...'
            }
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={!pdfLoaded || loading}
          />
          <button
            className="send-btn"
            onClick={handleSend}
            disabled={!pdfLoaded || !input.trim() || loading}
          >
            Send →
          </button>
        </div>
      </div>
    </div>
  );
}

function Message({ message }) {
  const [showSources, setShowSources] = useState(false);
  const { role, content, sources, isError } = message;

  return (
    <div className={`message ${role}`}>
      <div className="message-label">{role === 'user' ? 'You' : 'AI'}</div>
      <div
        className="message-bubble"
        style={isError ? { background: 'var(--red)', color: 'var(--white)' } : {}}
      >
        {content}
      </div>
      {sources && sources.length > 0 && (
        <>
          <button
            className="sources-toggle"
            onClick={() => setShowSources((s) => !s)}
          >
            {showSources ? '▾ Hide Sources' : '▸ Show Sources'} ({sources.length})
          </button>
          {showSources && (
            <div className="sources-list">
              {sources.map((s, i) => (
                <div key={i} className="source-item">
                  <div className="source-meta">
                    📖 Page {s.page} · Relevance: {Math.round(s.relevance * 100)}%
                  </div>
                  <div>{s.chunk}</div>
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default ChatInterface;
