# English Buddy — 小学英语助教 Agent

## 项目简介
面向小学生的英语学习 AI 助手，支持单词查询、发音朗读、拍照识别、AI 对话辅导。

## 技术栈
- **前端**: React + Vite (H5 Mobile Web)
- **后端**: Python FastAPI
- **AI**: 通义千问 Qwen (文字+视觉)
- **TTS**: Edge TTS (微软高质量语音)
- **数据库**: SQLite

## 快速开始

### 1. 配置 API Key
```bash
cd backend
cp .env.example .env
# 编辑 .env，填入你的 DashScope API Key
```

### 2. 启动后端
```bash
cd backend
pip install -r requirements.txt
python -m app.main
```
后端运行在 http://localhost:8000

### 3. 启动前端
```bash
cd frontend
npm install
npm run dev
```
前端运行在 http://localhost:5173

### 4. 在手机上访问
确保手机和电脑在同一局域网，访问 `http://<电脑IP>:5173`

## 项目结构
```
personal-agent/
├── frontend/         # React + Vite 前端
│   └── src/
│       ├── pages/    # 页面组件
│       ├── services/ # API 调用
│       └── index.css # 全局样式
├── backend/          # Python FastAPI 后端
│   ├── app/
│   │   ├── routers/  # API 路由
│   │   ├── services/ # 业务逻辑
│   │   ├── models/   # 数据模型
│   │   └── prompts/  # AI Prompt
│   └── data/
│       └── dictionary/ # 英语词库（按年级）
└── README.md
```
