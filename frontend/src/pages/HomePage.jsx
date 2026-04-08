import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getDictionaryStats, getWordBookStats } from '../services/api';

export default function HomePage() {
  const [dictStats, setDictStats] = useState(null);
  const [bookStats, setBookStats] = useState(null);

  useEffect(() => {
    getDictionaryStats().then(setDictStats).catch(() => {});
    getWordBookStats().then(setBookStats).catch(() => {});
  }, []);

  return (
    <div className="page page-enter">
      {/* 顶部欢迎区域 */}
      <div className="page-header">
        <div style={{ fontSize: '3rem', marginBottom: '8px' }}>🎓</div>
        <h1 className="page-title">English Buddy</h1>
        <p className="page-subtitle">你的英语小伙伴 ✨</p>
      </div>

      {/* 学习统计 */}
      <div className="stats-bar">
        <div className="stat-item">
          <div className="stat-value">{dictStats?.total_words || '--'}</div>
          <div className="stat-label">词库总量</div>
        </div>
        <div className="stat-item">
          <div className="stat-value">{bookStats?.total_words || 0}</div>
          <div className="stat-label">已收藏</div>
        </div>
        <div className="stat-item">
          <div className="stat-value">{bookStats?.today_learned || 0}</div>
          <div className="stat-label">今日学习</div>
        </div>
      </div>

      {/* 功能入口 */}
      <div className="feature-grid">
        <Link to="/chat" className="feature-card purple">
          <span className="feature-icon">💬</span>
          <div className="feature-title">AI 对话</div>
          <div className="feature-desc">和英语老师聊天</div>
        </Link>

        <Link to="/words" className="feature-card green">
          <span className="feature-icon">📖</span>
          <div className="feature-title">单词学习</div>
          <div className="feature-desc">查单词、听发音</div>
        </Link>

        <Link to="/photo" className="feature-card orange">
          <span className="feature-icon">📷</span>
          <div className="feature-title">拍照识别</div>
          <div className="feature-desc">拍课本、识英语</div>
        </Link>

        <Link to="/practice" className="feature-card blue">
          <span className="feature-icon">🎙️</span>
          <div className="feature-title">语音练习</div>
          <div className="feature-desc">跟读、评测发音</div>
        </Link>
      </div>

      {/* 快速开始 */}
      <div style={{ marginTop: '24px' }}>
        <Link to="/chat" className="btn btn-primary btn-lg btn-block">
          🚀 开始学习
        </Link>
      </div>
    </div>
  );
}
