import { useState, useEffect } from 'react';
import { getRandomWords, playTTS, speakWithBrowser } from '../services/api';

export default function PracticePage() {
  const [words, setWords] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [grade, setGrade] = useState(4);
  const [showMeaning, setShowMeaning] = useState(false);

  useEffect(() => {
    loadWords();
  }, [grade]);

  const loadWords = async () => {
    try {
      const res = await getRandomWords(grade, 10);
      setWords(res.words || []);
      setCurrentIndex(0);
      setShowMeaning(false);
    } catch (err) {
      console.error('加载失败:', err);
    }
  };

  const currentWord = words[currentIndex];

  const handleNext = () => {
    if (currentIndex < words.length - 1) {
      setCurrentIndex(prev => prev + 1);
      setShowMeaning(false);
    } else {
      loadWords(); // 重新加载一批
    }
  };

  const handlePrev = () => {
    if (currentIndex > 0) {
      setCurrentIndex(prev => prev - 1);
      setShowMeaning(false);
    }
  };

  const handleSpeak = async (text, speed = 1.0) => {
    try {
      await playTTS(text, speed);
    } catch {
      await speakWithBrowser(text, speed);
    }
  };

  if (!currentWord) {
    return (
      <div className="page page-enter">
        <div className="page-header">
          <h1 className="page-title">🎙️ 语音练习</h1>
        </div>
        <div className="empty-state">
          <div className="empty-icon">🔄</div>
          <div className="empty-text">加载中...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="page page-enter">
      <div className="page-header">
        <h1 className="page-title">🎙️ 语音练习</h1>
        <p className="page-subtitle">听发音，跟着读</p>
      </div>

      {/* 年级选择 */}
      <div className="grade-tabs">
        {[3, 4, 5, 6].map(g => (
          <button
            key={g}
            className={`grade-tab ${grade === g ? 'active' : ''}`}
            onClick={() => setGrade(g)}
          >
            {g}年级
          </button>
        ))}
      </div>

      {/* 进度 */}
      <div style={{
        textAlign: 'center',
        fontSize: '0.85rem',
        color: 'var(--text-secondary)',
        marginBottom: '16px',
      }}>
        {currentIndex + 1} / {words.length}
      </div>

      {/* 单词卡片（大卡片） */}
      <div className="card" style={{
        textAlign: 'center',
        padding: '32px 24px',
        marginBottom: '16px',
      }}>
        <div style={{ fontSize: '2.5rem', fontWeight: 800, color: 'var(--primary)', marginBottom: '8px' }}>
          {currentWord.word}
        </div>
        <div style={{ fontSize: '1.1rem', color: 'var(--text-secondary)', fontStyle: 'italic', marginBottom: '16px' }}>
          {currentWord.phonetic}
        </div>

        {/* 发音按钮组 */}
        <div style={{ display: 'flex', gap: '12px', justifyContent: 'center', marginBottom: '16px' }}>
          <button
            className="btn btn-primary"
            onClick={() => handleSpeak(currentWord.word)}
          >
            🔊 正常速度
          </button>
          <button
            className="btn btn-secondary"
            onClick={() => handleSpeak(currentWord.word, 0.6)}
          >
            🐢 慢速
          </button>
        </div>

        {/* 显示/隐藏释义 */}
        <button
          className="btn btn-sm btn-accent"
          onClick={() => setShowMeaning(!showMeaning)}
        >
          {showMeaning ? '🙈 隐藏释义' : '👀 查看释义'}
        </button>

        {showMeaning && (
          <div style={{
            marginTop: '16px',
            padding: '16px',
            background: 'var(--bg-input)',
            borderRadius: '12px',
            animation: 'slideIn 0.3s ease',
          }}>
            <div style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '8px' }}>
              {currentWord.meaning}
            </div>
            {currentWord.pronunciation_tips && (
              <div style={{ fontSize: '0.85rem', color: 'var(--accent-warm)' }}>
                💡 {currentWord.pronunciation_tips}
              </div>
            )}
            {currentWord.sentences?.[0] && (
              <div style={{ marginTop: '12px' }}>
                <div style={{ fontSize: '0.9rem', fontWeight: 600 }}>
                  {currentWord.sentences[0].en}
                </div>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                  {currentWord.sentences[0].zh}
                </div>
                <button
                  className="btn btn-sm btn-success"
                  onClick={() => handleSpeak(currentWord.sentences[0].en)}
                  style={{ marginTop: '8px' }}
                >
                  🔊 听例句
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* 导航按钮 */}
      <div style={{ display: 'flex', gap: '12px' }}>
        <button
          className="btn btn-secondary"
          onClick={handlePrev}
          disabled={currentIndex === 0}
          style={{ flex: 1 }}
        >
          ⬅️ 上一个
        </button>
        <button
          className="btn btn-primary"
          onClick={handleNext}
          style={{ flex: 1 }}
        >
          {currentIndex < words.length - 1 ? '➡️ 下一个' : '🔄 换一批'}
        </button>
      </div>

      {/* 提示 */}
      <div className="card" style={{ marginTop: '16px', padding: '12px 16px' }}>
        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
          💡 <strong>练习方法：</strong>先听标准发音 → 自己跟读 → 再听一遍对比 → 查看释义加深记忆
        </div>
      </div>
    </div>
  );
}
