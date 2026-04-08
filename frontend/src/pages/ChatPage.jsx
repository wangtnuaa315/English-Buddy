import { useState, useEffect, useRef } from 'react';
import { sendMessage, getSessionMessages, getChatSessions } from '../services/api';
import { playTTS } from '../services/api';

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const messagesEndRef = useRef(null);

  // 欢迎消息
  useEffect(() => {
    if (messages.length === 0) {
      setMessages([{
        role: 'assistant',
        content: '你好呀！😊 我是 **English Buddy**，你的英语小伙伴！\n\n你可以问我：\n- 🔤 "apple 怎么读？"\n- 📝 "teacher 是什么意思？"\n- 💡 "教我一些动物的英语"\n\n快来试试吧！',
      }]);
    }
  }, []);

  // 自动滚动到底部
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    const text = input.trim();
    if (!text || loading) return;

    // 添加用户消息
    setMessages(prev => [...prev, { role: 'user', content: text }]);
    setInput('');
    setLoading(true);

    try {
      const res = await sendMessage(text, sessionId);
      setSessionId(res.session_id);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: res.reply,
        speak_text: res.speak_text || null,  // 存储要朗读的英文单词
      }]);
    } catch (err) {
      const detail =
        err?.response?.data?.detail ||
        err?.response?.data?.message ||
        err?.message ||
        '未知错误';
      console.error('聊天请求失败:', err);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `哎呀，我暂时无法回答。\n\n错误：${detail}`,
      }]);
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

  // 语音播放——只朗读英语单词本身
  const handleSpeak = (msg) => {
    const word = msg.speak_text;
    if (word) {
      playTTS(word);
    }
    // 没有单词时静默（按钮已通过样式提示禁用状态）
  };

  // 简单 Markdown 渲染
  const renderContent = (content) => {
    return content
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\n/g, '<br/>');
  };

  return (
    <div className="chat-container">
      {/* 头部 */}
      <div className="chat-header">
        <h2 style={{ fontSize: '1.1rem', fontWeight: 700 }}>
          💬 AI 英语老师
        </h2>
      </div>

      {/* 消息列表 */}
      <div className="chat-messages">
        {messages.map((msg, i) => (
          <div key={i} className={`chat-bubble ${msg.role}`}>
            <div dangerouslySetInnerHTML={{ __html: renderContent(msg.content) }} />
            {msg.role === 'assistant' && (
              <button
                className="speak-btn"
                onClick={() => handleSpeak(msg)}
                style={{
                  marginTop: '8px',
                  width: '32px',
                  height: '32px',
                  fontSize: '0.9rem',
                  opacity: msg.speak_text ? 1 : 0.35,
                  cursor: msg.speak_text ? 'pointer' : 'default',
                }}
                title={msg.speak_text ? `朗读：${msg.speak_text}` : '无可朗读的英语单词'}
                disabled={!msg.speak_text}
              >
                🔊
              </button>
            )}
          </div>
        ))}

        {/* 加载动画 */}
        {loading && (
          <div className="chat-bubble assistant">
            <div className="loading-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* 输入区域 */}
      <div className="chat-input-area">
        <input
          className="chat-input"
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="输入你的问题..."
          disabled={loading}
        />
        <button
          className="chat-send-btn"
          onClick={handleSend}
          disabled={!input.trim() || loading}
        >
          ➤
        </button>
      </div>
    </div>
  );
}
