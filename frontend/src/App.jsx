import { useEffect, useRef, useState } from 'react';

const starterPrompts = [
  'Explain simple Math equations',
  'Help me plan a step by step solutions',
  'What is a good way to learn Math?',
];

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [pending, setPending] = useState(false);
  const [error, setError] = useState('');
  const scrollRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
  }, [messages, pending]);

  async function sendMessage(value = input) {
    const text = value.trim();
    if (!text || pending) return;
    const next = [...messages, { role: 'user', content: text }];
    setMessages(next);
    setInput('');
    setError('');
    setPending(true);
    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: next }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || 'Could not get a response.');
      setMessages([...next, { role: 'assistant', content: data.reply }]);
    } catch (err) {
      setError(err.message || 'Something went wrong. Please try again.');
      inputRef.current?.focus();
    } finally {
      setPending(false);
    }
  }

  function onSubmit(event) {
    event.preventDefault();
    sendMessage();
  }

  function startFresh() {
    setMessages([]);
    setError('');
    setInput('');
    inputRef.current?.focus();
  }

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#" aria-label="AI Chat home" onClick={(e) => { e.preventDefault(); startFresh(); }}>
          <span className="brand-mark">✳</span><span>Your Math Tutor</span>
        </a>
        <button className="new-chat" onClick={startFresh}><span>＋</span> New conversation</button>
        <div className="sidebar-bottom">
          <div className="account-avatar">Y</div>
          <div><strong>Your workspace</strong><span>AI assistant</span></div>
          <span className="menu-dots">•••</span>
        </div>
      </aside>

      <section className="chat-area">
        <header className="topbar">
          <div className="model-label"><span className="status-dot" /> Assistant <span className="chevron">⌄</span></div>
          <button className="share-button" onClick={() => navigator.clipboard?.writeText(window.location.href)}>↗ <span>Share</span></button>
        </header>

        <div className={`conversation ${messages.length ? 'has-messages' : ''}`} ref={scrollRef}>
          {messages.length === 0 ? (
            <div className="welcome">
              <div className="welcome-icon">✳</div>
              <p className="eyebrow">A LITTLE HELP GOES A LONG WAY</p>
              <h1>What’s on your mind?</h1>
              <p className="welcome-copy">Ask a question, explore an idea, or get help with whatever you’re working on.</p>
              <div className="suggestions">
                {starterPrompts.map((prompt, index) => (
                  <button key={prompt} className="suggestion" onClick={() => sendMessage(prompt)} disabled={pending}>
                    <span className={`suggestion-icon tone-${index}`}>{['✧', '◷', '⌘'][index]}</span>
                    <span>{prompt}</span><span className="suggestion-arrow">↗</span>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="message-list">
              {messages.map((message, index) => (
                <article className={`message-row ${message.role}`} key={`${index}-${message.role}`}>
                  <div className="message-avatar">{message.role === 'assistant' ? '✳' : 'Y'}</div>
                  <div className="message-content">
                    <div className="message-author">{message.role === 'assistant' ? 'Assistant' : 'You'}</div>
                    <div className="message-text">{message.content}</div>
                  </div>
                </article>
              ))}
              {pending && <article className="message-row assistant"><div className="message-avatar">✳</div><div className="message-content"><div className="message-author">Assistant</div><div className="typing"><i /><i /><i /></div></div></article>}
            </div>
          )}
        </div>

        <div className="composer-wrap">
          {error && <div className="error-message" role="alert">{error}</div>}
          <form className="composer" onSubmit={onSubmit}>
            <textarea
              ref={inputRef}
              value={input}
              onChange={(event) => setInput(event.target.value)}
              onKeyDown={(event) => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); onSubmit(event); } }}
              placeholder="Your Math Tutor..."
              aria-label="Your Math Tutor"
              rows="1"
              maxLength="12000"
              disabled={pending}
            />
            <div className="composer-footer">
              <span className="input-hint"><kbd>↵</kbd> to send <span>·</span> <kbd>⇧ ↵</kbd> for new line</span>
              <button className="send-button" type="submit" aria-label="Send message" disabled={pending || !input.trim()}>{pending ? '…' : '↑'}</button>
            </div>
          </form>
          <p className="disclaimer">AI can make mistakes. Check important information.</p>
        </div>
      </section>
    </main>
  );
}
