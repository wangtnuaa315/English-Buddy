import { useState } from 'react';
import { recognizeImage, playTTS, addToWordBook } from '../services/api';

export default function PhotoPage() {
  const [imagePreview, setImagePreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // 预览图片
    const reader = new FileReader();
    reader.onload = (ev) => setImagePreview(ev.target.result);
    reader.readAsDataURL(file);

    // 发送识别
    setLoading(true);
    setResult(null);
    try {
      const res = await recognizeImage(file);
      setResult(res);
    } catch (err) {
      console.error('识别失败:', err);
      setResult({ error: '识别失败，请重试' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page page-enter">
      <div className="page-header">
        <h1 className="page-title">📷 拍照识别</h1>
        <p className="page-subtitle">拍课本或作业，AI 帮你识别英语</p>
      </div>

      {/* 拍照/选图 */}
      <div className="card" style={{ textAlign: 'center', marginBottom: '16px' }}>
        {imagePreview ? (
          <img
            src={imagePreview}
            alt="预览"
            style={{ width: '100%', borderRadius: '12px', marginBottom: '12px' }}
          />
        ) : (
          <div style={{
            padding: '48px 24px',
            border: '2px dashed var(--border)',
            borderRadius: '12px',
            marginBottom: '12px',
          }}>
            <div style={{ fontSize: '3rem', marginBottom: '8px' }}>📸</div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
              点击下方按钮拍照或选择图片
            </p>
          </div>
        )}

        <div style={{ display: 'flex', gap: '8px' }}>
          <label className="btn btn-primary" style={{ flex: 1, cursor: 'pointer' }}>
            📷 拍照
            <input
              type="file"
              accept="image/*"
              capture="environment"
              onChange={handleFileChange}
              style={{ display: 'none' }}
            />
          </label>
          <label className="btn btn-secondary" style={{ flex: 1, cursor: 'pointer' }}>
            🖼️ 选图
            <input
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              style={{ display: 'none' }}
            />
          </label>
        </div>
      </div>

      {/* 加载中 */}
      {loading && (
        <div className="card" style={{ textAlign: 'center' }}>
          <div className="loading-dots" style={{ justifyContent: 'center' }}>
            <span></span><span></span><span></span>
          </div>
          <p style={{ color: 'var(--text-secondary)', marginTop: '8px', fontSize: '0.9rem' }}>
            AI 正在识别中...
          </p>
        </div>
      )}

      {/* 识别结果 */}
      {result && !result.error && (
        <div>
          {/* 上下文描述 */}
          {result.context && (
            <div className="card" style={{ marginBottom: '12px' }}>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                📋 {result.context}
              </div>
            </div>
          )}

          {/* 识别到的句子 */}
          {result.recognized_sentences?.length > 0 && (
            <div className="card" style={{ marginBottom: '12px' }}>
              <h3 style={{ fontSize: '0.95rem', fontWeight: 700, marginBottom: '8px' }}>
                📝 识别到的句子
              </h3>
              {result.recognized_sentences.map((s, i) => (
                <div key={i} style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  padding: '8px 0',
                  borderBottom: i < result.recognized_sentences.length - 1 ? '1px solid var(--border)' : 'none',
                }}>
                  <span style={{ fontSize: '0.9rem' }}>{s}</span>
                  <button
                    className="speak-btn"
                    onClick={() => playTTS(s)}
                    style={{ width: '32px', height: '32px', fontSize: '0.9rem', flexShrink: 0 }}
                  >
                    🔊
                  </button>
                </div>
              ))}
            </div>
          )}

          {/* 识别到的单词 */}
          {result.word_details?.length > 0 && (
            <div>
              <h3 style={{ fontSize: '0.95rem', fontWeight: 700, marginBottom: '8px' }}>
                🔤 识别到的单词
              </h3>
              {result.word_details.map((w, i) => (
                <div key={i} className="word-card">
                  <div className="word-main">
                    <div>
                      <span className="word-text">{w.word}</span>
                    </div>
                    <div style={{ display: 'flex', gap: '8px' }}>
                      <button
                        className="speak-btn"
                        onClick={() => playTTS(w.word)}
                        style={{ width: '32px', height: '32px', fontSize: '0.9rem' }}
                      >
                        🔊
                      </button>
                      {w.in_dictionary !== false && w.meaning && (
                        <button
                          className="btn btn-sm btn-accent"
                          onClick={() => addToWordBook(w.word, w.phonetic, w.meaning, w.grade, w.category)}
                          style={{ padding: '4px 10px', fontSize: '0.8rem' }}
                        >
                          ⭐
                        </button>
                      )}
                    </div>
                  </div>
                  {w.phonetic && <div className="word-phonetic">{w.phonetic}</div>}
                  {w.meaning && <div className="word-meaning">{w.meaning}</div>}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* 错误 */}
      {result?.error && (
        <div className="card" style={{ textAlign: 'center', color: 'var(--danger)' }}>
          ❌ {result.error}
        </div>
      )}
    </div>
  );
}
