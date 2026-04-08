import { useState, useEffect } from 'react';
import { searchWords, getWordsByGrade, playTTS, addToWordBook } from '../services/api';

export default function WordsPage() {
  const [words, setWords] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [activeGrade, setActiveGrade] = useState(4);
  const [loading, setLoading] = useState(false);
  const [expandedWord, setExpandedWord] = useState(null);
  const [playingWord, setPlayingWord] = useState(null);

  const grades = [3, 4, 5, 6];

  // 加载年级单词
  useEffect(() => {
    loadGradeWords(activeGrade);
  }, [activeGrade]);

  const loadGradeWords = async (grade) => {
    setLoading(true);
    try {
      const res = await getWordsByGrade(grade);
      setWords(res.words || []);
    } catch (err) {
      console.error('加载词库失败:', err);
      setWords([]);
    } finally {
      setLoading(false);
    }
  };

  // 搜索
  const handleSearch = async (query) => {
    setSearchQuery(query);
    if (!query.trim()) {
      loadGradeWords(activeGrade);
      return;
    }
    setLoading(true);
    try {
      const res = await searchWords(query);
      setWords(res.words || []);
    } catch (err) {
      console.error('搜索失败:', err);
    } finally {
      setLoading(false);
    }
  };

  // 发音
  const handleSpeak = async (word) => {
    setPlayingWord(word);
    try {
      await playTTS(word);
    } catch (err) {
      console.error('发音失败:', err);
    } finally {
      setTimeout(() => setPlayingWord(null), 1000);
    }
  };

  // 收藏到单词本
  const handleCollect = async (wordDetail) => {
    try {
      await addToWordBook(
        wordDetail.word,
        wordDetail.phonetic,
        wordDetail.meaning,
        wordDetail.grade,
        wordDetail.category
      );
      alert(`✅ 已添加 "${wordDetail.word}" 到单词本！`);
    } catch (err) {
      console.error('收藏失败:', err);
    }
  };

  return (
    <div className="page page-enter">
      <div className="page-header">
        <h1 className="page-title">📖 单词学习</h1>
        <p className="page-subtitle">选择年级，开始学习</p>
      </div>

      {/* 搜索框 */}
      <div className="search-bar">
        <span className="search-icon">🔍</span>
        <input
          className="input"
          placeholder="搜索单词或中文..."
          value={searchQuery}
          onChange={e => handleSearch(e.target.value)}
        />
      </div>

      {/* 年级选择 */}
      <div className="grade-tabs">
        {grades.map(g => (
          <button
            key={g}
            className={`grade-tab ${activeGrade === g ? 'active' : ''}`}
            onClick={() => { setActiveGrade(g); setSearchQuery(''); }}
          >
            {g}年级
          </button>
        ))}
      </div>

      {/* 单词列表 */}
      {loading ? (
        <div className="empty-state">
          <div className="loading-dots">
            <span></span><span></span><span></span>
          </div>
        </div>
      ) : words.length === 0 ? (
        <div className="empty-state">
          <div className="empty-icon">📚</div>
          <div className="empty-text">暂无单词数据</div>
        </div>
      ) : (
        words.map((w, i) => (
          <div
            key={`${w.word}-${i}`}
            className="word-card"
            onClick={() => setExpandedWord(expandedWord === i ? null : i)}
          >
            <div className="word-main">
              <div>
                <span className="word-text">{w.word}</span>
                <span className="word-category" style={{ marginLeft: '8px' }}>
                  {w.category}
                </span>
              </div>
              <div style={{ display: 'flex', gap: '8px' }}>
                <button
                  className={`speak-btn ${playingWord === w.word ? 'playing' : ''}`}
                  onClick={(e) => { e.stopPropagation(); handleSpeak(w.word); }}
                  title="听发音"
                >
                  🔊
                </button>
                <button
                  className="btn btn-sm btn-accent"
                  onClick={(e) => { e.stopPropagation(); handleCollect(w); }}
                  title="添加到单词本"
                  style={{ padding: '4px 10px', fontSize: '0.8rem' }}
                >
                  ⭐
                </button>
              </div>
            </div>

            <div className="word-phonetic">{w.phonetic}</div>
            <div className="word-meaning">{w.meaning}</div>

            {/* 展开详情 */}
            {expandedWord === i && (
              <div style={{ animation: 'slideIn 0.3s ease' }}>
                {w.pronunciation_tips && (
                  <div className="word-tips">
                    💡 发音技巧：{w.pronunciation_tips}
                  </div>
                )}

                {w.sentences && w.sentences.length > 0 && (
                  <div className="word-sentences">
                    <div style={{ fontSize: '0.8rem', fontWeight: 700, marginBottom: '8px', color: 'var(--text-secondary)' }}>
                      📝 例句：
                    </div>
                    {w.sentences.map((s, si) => (
                      <div key={si} className="word-sentence">
                        <div className="word-sentence-en">{s.en}</div>
                        <div className="word-sentence-zh">{s.zh}</div>
                      </div>
                    ))}
                  </div>
                )}

                {w.common_mistakes && w.common_mistakes.length > 0 && (
                  <div style={{ marginTop: '12px', padding: '8px 12px', background: '#FFEBEE', borderRadius: '8px', fontSize: '0.8rem', color: '#C62828' }}>
                    ⚠️ 常见错误：{w.common_mistakes.join('；')}
                  </div>
                )}

                {/* 读句子按钮 */}
                {w.sentences && w.sentences.length > 0 && (
                  <button
                    className="btn btn-success btn-sm"
                    onClick={(e) => { e.stopPropagation(); handleSpeak(w.sentences[0].en); }}
                    style={{ marginTop: '12px' }}
                  >
                    🔊 听例句发音
                  </button>
                )}
              </div>
            )}
          </div>
        ))
      )}
    </div>
  );
}
