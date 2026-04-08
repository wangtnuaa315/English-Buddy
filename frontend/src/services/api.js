import axios from 'axios';

// 使用相对路径，通过 Vite dev server proxy 转发到后端
// 这样无论是 localhost 还是局域网 IP 访问，都能正常工作
const API_BASE = import.meta.env.VITE_API_URL || '';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 65000,
});


// ===== 词库 API =====

export async function lookupWord(word) {
  const res = await api.get(`/api/dictionary/lookup/${encodeURIComponent(word)}`);
  return res.data;
}

export async function searchWords(query, limit = 20) {
  const res = await api.get('/api/dictionary/search', { params: { q: query, limit } });
  return res.data;
}

export async function getWordsByGrade(grade) {
  const res = await api.get(`/api/dictionary/grade/${grade}`);
  return res.data;
}

export async function getRandomWords(grade = 0, count = 10) {
  const res = await api.get('/api/dictionary/random', { params: { grade, count } });
  return res.data;
}

export async function getDictionaryStats() {
  const res = await api.get('/api/dictionary/stats');
  return res.data;
}

// ===== 对话 API =====

export async function sendMessage(message, sessionId = null) {
  const res = await api.post('/api/chat/send', {
    message,
    session_id: sessionId,
  });
  return res.data;
}

export async function getChatSessions() {
  const res = await api.get('/api/chat/sessions');
  return res.data;
}

export async function getSessionMessages(sessionId) {
  const res = await api.get(`/api/chat/sessions/${sessionId}/messages`);
  return res.data;
}

export async function deleteSession(sessionId) {
  const res = await api.delete(`/api/chat/sessions/${sessionId}`);
  return res.data;
}

// ===== 发音 API =====

export function getTTSUrl(text, speed = 1.0) {
  return `${API_BASE}/api/pronunciation/tts`;
}

export async function playTTS(text, speed = 1.0) {
  try {
    const res = await api.post('/api/pronunciation/tts', { text, speed }, {
      responseType: 'blob',
    });
    const audioUrl = URL.createObjectURL(res.data);
    const audio = new Audio(audioUrl);
    await audio.play();
    return audio;
  } catch (err) {
    // 降级使用浏览器原生 TTS
    console.warn('Edge TTS 失败，使用浏览器原生 TTS:', err);
    return speakWithBrowser(text);
  }
}

export function speakWithBrowser(text, rate = 1.0) {
  return new Promise((resolve) => {
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = 'en-US';
    utterance.rate = rate;
    utterance.onend = resolve;
    window.speechSynthesis.speak(utterance);
  });
}

// ===== OCR API =====

export async function recognizeImage(file) {
  const formData = new FormData();
  formData.append('file', file);
  const res = await api.post('/api/ocr/recognize', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data;
}

// ===== 单词本 API =====

export async function getWordBook(grade = 0) {
  const params = grade > 0 ? { grade } : {};
  const res = await api.get('/api/wordbook/', { params });
  return res.data;
}

export async function addToWordBook(word, phonetic, meaning, grade, category) {
  const res = await api.post('/api/wordbook/add', {
    word, phonetic, meaning, grade, category,
  });
  return res.data;
}

export async function removeFromWordBook(wordId) {
  const res = await api.delete(`/api/wordbook/${wordId}`);
  return res.data;
}

export async function getWordBookStats() {
  const res = await api.get('/api/wordbook/stats');
  return res.data;
}

export default api;
