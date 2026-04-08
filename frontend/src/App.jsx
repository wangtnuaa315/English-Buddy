import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import HomePage from './pages/HomePage';
import ChatPage from './pages/ChatPage';
import WordsPage from './pages/WordsPage';
import PhotoPage from './pages/PhotoPage';
import PracticePage from './pages/PracticePage';
import './index.css';

function BottomNav() {
  return (
    <nav className="bottom-nav">
      <NavLink to="/" end className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
        <span className="nav-icon">🏠</span>
        首页
      </NavLink>
      <NavLink to="/chat" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
        <span className="nav-icon">💬</span>
        对话
      </NavLink>
      <NavLink to="/words" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
        <span className="nav-icon">📖</span>
        单词
      </NavLink>
      <NavLink to="/photo" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
        <span className="nav-icon">📷</span>
        拍照
      </NavLink>
      <NavLink to="/practice" className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}>
        <span className="nav-icon">🎙️</span>
        练习
      </NavLink>
    </nav>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/chat" element={<ChatPage />} />
        <Route path="/words" element={<WordsPage />} />
        <Route path="/photo" element={<PhotoPage />} />
        <Route path="/practice" element={<PracticePage />} />
      </Routes>
      <BottomNav />
    </BrowserRouter>
  );
}

export default App;
