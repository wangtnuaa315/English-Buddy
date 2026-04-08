# 小学英语助教 Agent — 实现方案（已确认版）

## 技术选型确认

| 决策项 | 选择 | 备注 |
|--------|------|------|
| 平台 | **H5 Mobile Web** | 后续可迁移至其他平台 |
| AI 模型 | **通义千问 Qwen** | 支持文字/视觉/语音多模态 |
| 后端语言 | **Python (FastAPI)** | 用户熟悉 |
| 数据持久化 | **SQLite** | 个人使用，轻量足够 |
| 发音评测 | **Whisper + 音素级评分** | 小学阶段需要精确度 |
| 目标用户 | 自己孩子 | 暂不考虑多用户 |

---

## 系统架构

```mermaid
graph TB
    subgraph "前端 H5 (React + Vite)"
        HOME[首页入口]
        PHOTO[拍照识别页]
        VOICE[语音练习页]
        CHAT[AI 对话页]
        BOOK[单词本页]
        
        HOME --> PHOTO
        HOME --> VOICE
        HOME --> CHAT
        HOME --> BOOK
    end

    subgraph "后端 (Python FastAPI)"
        API[API Gateway]
        OCR_SVC[OCR 识别服务]
        TTS_SVC[TTS 发音服务]
        STT_SVC[STT 语音识别]
        EVAL_SVC[发音评测引擎]
        CHAT_SVC[AI 对话服务]
        DICT_SVC[词库服务]
    end

    subgraph "AI 服务 (通义千问)"
        QWEN_TEXT[Qwen-Turbo 文字]
        QWEN_VL[Qwen-VL 视觉]
        QWEN_AUDIO[Qwen-Audio 语音]
    end

    subgraph "数据层"
        SQLITE[(SQLite 数据库)]
        WORDS[(英语词库 JSON)]
        AUDIO_FILES[(发音音频缓存)]
    end

    PHOTO --> API
    VOICE --> API
    CHAT --> API
    BOOK --> API

    API --> OCR_SVC --> QWEN_VL
    API --> CHAT_SVC --> QWEN_TEXT
    API --> STT_SVC --> QWEN_AUDIO
    API --> EVAL_SVC
    API --> DICT_SVC --> WORDS
    API --> TTS_SVC

    CHAT_SVC --> SQLITE
    DICT_SVC --> SQLITE
    EVAL_SVC --> SQLITE
```

---

## 项目目录结构

```
personal-agent/
├── frontend/                   # 前端 React + Vite
│   ├── public/
│   │   └── icons/              # PWA 图标
│   ├── src/
│   │   ├── assets/             # 静态资源（图片、字体）
│   │   ├── components/         # 通用组件
│   │   │   ├── AudioPlayer.jsx     # 发音播放器
│   │   │   ├── WordCard.jsx        # 单词卡片
│   │   │   ├── PhoneticDisplay.jsx # 音标展示
│   │   │   ├── ScoreDisplay.jsx    # 评分展示
│   │   │   ├── ChatBubble.jsx      # 对话气泡
│   │   │   └── CameraCapture.jsx   # 拍照组件
│   │   ├── pages/              # 页面
│   │   │   ├── HomePage.jsx        # 首页
│   │   │   ├── PhotoPage.jsx       # 拍照识别
│   │   │   ├── VoicePage.jsx       # 语音练习
│   │   │   ├── ChatPage.jsx        # AI 对话
│   │   │   └── WordBookPage.jsx    # 单词本
│   │   ├── hooks/              # 自定义 Hooks
│   │   │   ├── useAudio.js         # 音频录制/播放
│   │   │   ├── useCamera.js        # 摄像头调用
│   │   │   └── useSpeech.js        # 语音合成
│   │   ├── services/           # API 调用
│   │   │   └── api.js
│   │   ├── styles/             # CSS 样式
│   │   │   └── index.css
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
├── backend/                    # 后端 Python FastAPI
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py             # FastAPI 入口
│   │   ├── config.py           # 配置管理
│   │   ├── routers/            # API 路由
│   │   │   ├── ocr.py              # OCR 识别
│   │   │   ├── pronunciation.py    # 发音 & 评测
│   │   │   ├── chat.py             # AI 对话
│   │   │   ├── dictionary.py       # 词库查询
│   │   │   └── wordbook.py         # 单词本
│   │   ├── services/           # 业务逻辑
│   │   │   ├── qwen_service.py     # 通义千问 API
│   │   │   ├── ocr_service.py      # OCR 服务
│   │   │   ├── tts_service.py      # TTS 发音
│   │   │   ├── stt_service.py      # 语音识别
│   │   │   ├── eval_service.py     # 发音评测
│   │   │   └── dict_service.py     # 词库服务
│   │   ├── models/             # 数据模型
│   │   │   ├── database.py         # SQLite 连接
│   │   │   └── schemas.py          # Pydantic 模型
│   │   └── prompts/            # AI Prompt 模板
│   │       ├── tutor.py            # 辅导 Prompt
│   │       └── evaluator.py        # 评测 Prompt
│   ├── data/
│   │   └── dictionary/         # 英语词库
│   │       ├── grade3.json         # 三年级词汇
│   │       ├── grade4.json         # 四年级词汇
│   │       ├── grade5.json         # 五年级词汇
│   │       ├── grade6.json         # 六年级词汇
│   │       └── schema.md           # 词库格式说明
│   ├── tests/
│   ├── requirements.txt
│   └── .env                    # API Key 等敏感配置
│
└── README.md
```

---

## Proposed Changes

### 1. 前端核心页面

---

#### [NEW] 首页 `HomePage.jsx`

四宫格功能入口，儿童友好的卡通风格 UI：

| 功能 | 图标 | 说明 |
|------|------|------|
| 📷 拍照识别 | 相机图标 | 拍课本/作业，AI 识别并讲解 |
| 🎙️ 语音练习 | 麦克风图标 | 选词/句 → 听发音 → 跟读 → 打分 |
| 💬 AI 对话 | 机器人图标 | 自由对话，AI 辅导答疑 |
| 📖 单词本 | 书本图标 | 收藏的单词，复习测试 |

设计要点：
- 顶部展示今日学习进度（已学单词数、练习时长）
- 底部导航栏
- 支持暗色模式
- 卡通化、色彩丰富，适合小学生

---

#### [NEW] 拍照识别页 `PhotoPage.jsx`

**流程：**
```
拍照/选图 → 上传后端 → Qwen-VL 识别 → 返回英语内容
→ 展示识别结果（单词高亮）→ 点击单词查看释义/音标 → 播放发音
```

**UI 要素：**
- 全屏相机预览 + 拍照按钮
- 识别结果卡片（可滑动）
- 每个单词可点击，展开详情（音标、释义、例句）
- 一键发音按钮
- "加入单词本" 按钮

---

#### [NEW] 语音练习页 `VoicePage.jsx`

**流程：**
```
选择年级/单元 → 展示单词/句子 → 播放标准发音
→ 学生按住录音跟读 → 上传后端评测 → 显示评分 + 反馈
```

**评分展示：**
```
┌────────────────────────────┐
│  apple  /ˈæp.əl/          │
│  🔊 听标准发音              │
│                            │
│  你的发音得分：92/100 ⭐⭐⭐⭐ │
│                            │
│  ✅ 整体发音清晰            │
│  ⚠️ 注意 /æ/ 的发音         │
│  💡 嘴巴张大一些，像说"啊"   │
│                            │
│  [🎙️ 再试一次]  [➡️ 下一个] │
└────────────────────────────┘
```

---

#### [NEW] AI 对话页 `ChatPage.jsx`

- 类似微信聊天界面
- 支持文字输入 + 语音输入
- AI 回复支持发音播放
- 对话历史自动保存到 SQLite
- 支持上下文连续对话

---

#### [NEW] 单词本页 `WordBookPage.jsx`

- 已收藏单词列表（按年级/分类筛选）
- 每个单词显示：单词、音标、释义、掌握度
- 复习模式：随机抽取 → 发音 → 拼写
- 学习统计图表

---

### 2. 后端 API 设计

---

#### [NEW] `app/main.py` — FastAPI 应用入口

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="English Buddy API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发阶段允许所有来源
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

#### [NEW] `app/routers/ocr.py` — 拍照识别 API

```python
@router.post("/api/ocr/recognize")
async def recognize_image(file: UploadFile):
    """
    接收图片 → 调用 Qwen-VL 识别英语内容
    返回：识别到的单词列表（含音标、释义）
    """
    # 1. 读取图片
    # 2. 调用 Qwen-VL：提取图片中的英语单词和句子
    # 3. 匹配词库，补充音标和释义
    # 4. 返回结构化结果
```

---

#### [NEW] `app/routers/pronunciation.py` — 发音评测 API

```python
@router.post("/api/pronunciation/evaluate")
async def evaluate_pronunciation(
    audio: UploadFile,  # 学生录音
    target_text: str,   # 目标单词/句子
):
    """
    发音评测流程：
    1. 调用 Whisper / Qwen-Audio 将学生录音转为文字
    2. 与目标文本进行音素级对比
    3. 生成评分 + 改进建议
    """
    return {
        "score": 85,
        "accuracy": 0.85,
        "fluency": 0.90,
        "completeness": 1.0,
        "feedback": "注意 'th' 的发音，舌尖要放在上下牙齿之间",
        "phoneme_details": [
            {"phoneme": "æ", "score": 90, "status": "good"},
            {"phoneme": "p", "score": 95, "status": "excellent"},
        ]
    }

@router.post("/api/pronunciation/tts")
async def text_to_speech(text: str, speed: float = 1.0):
    """
    生成标准英语发音音频
    使用 edge-tts（微软 Edge 浏览器 TTS，免费高质量）
    """
```

---

#### [NEW] `app/routers/chat.py` — AI 对话 API

```python
@router.post("/api/chat/send")
async def send_message(
    message: str,
    session_id: str,  # 会话 ID，用于保持上下文
):
    """
    1. 从 SQLite 加载该 session 的历史消息
    2. 构建 Prompt（系统角色 + 历史 + 当前消息）
    3. 调用 Qwen API
    4. 保存对话记录到 SQLite
    5. 返回 AI 回复
    """
```

---

#### [NEW] `app/services/qwen_service.py` — 通义千问服务

```python
import dashscope
from dashscope import Generation, MultiModalConversation

class QwenService:
    """统一封装通义千问 API 调用"""
    
    async def chat(self, messages: list, model="qwen-turbo") -> str:
        """文字对话"""
        
    async def vision(self, image_url: str, prompt: str) -> str:
        """图片识别（Qwen-VL）"""
        
    async def audio_transcribe(self, audio_path: str) -> str:
        """语音转文字（Qwen-Audio / Paraformer）"""
```

---

#### [NEW] `app/services/tts_service.py` — TTS 发音服务

```python
import edge_tts

class TTSService:
    """使用 edge-tts 生成高质量英语发音"""
    
    VOICE = "en-US-AvaMultilingualNeural"  # 清晰的美式英语
    
    async def generate(self, text: str, speed: float = 1.0) -> bytes:
        """生成发音音频（MP3 格式）"""
        communicate = edge_tts.Communicate(text, self.VOICE, rate=f"{speed:+.0%}")
        audio_data = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data += chunk["data"]
        return audio_data
```

> [!TIP]
> `edge-tts` 是免费的微软 TTS 服务，发音质量媲美真人，非常适合英语教学场景。

---

#### [NEW] `app/services/eval_service.py` — 发音评测引擎

```python
class PronunciationEvaluator:
    """
    发音评测算法：
    1. 将标准文本和学生录音都转为音素序列
    2. 使用编辑距离算法对比音素差异
    3. 根据差异类型给出不同权重的扣分
    4. 生成针对小学生的友好反馈
    """
    
    # 小学阶段重点关注的发音难点
    FOCUS_PHONEMES = {
        "th": "舌尖放在上下牙齿之间",
        "v": "上牙轻咬下嘴唇",
        "r": "舌头卷起来，不要碰到上颚",
        "l": "舌尖顶住上牙龈",
        "æ": "嘴巴张大，像说'啊'",
    }
    
    async def evaluate(self, audio_bytes: bytes, target_text: str) -> dict:
        """完整评测流程"""
        # 1. 语音转文字
        # 2. 音素提取与对比
        # 3. 计算各维度得分
        # 4. 生成反馈建议
```

---

### 3. 数据库设计

#### [NEW] `app/models/database.py` — SQLite Schema

```sql
-- 对话历史
CREATE TABLE chat_sessions (
    id TEXT PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT REFERENCES chat_sessions(id),
    role TEXT CHECK(role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 单词本
CREATE TABLE word_book (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL,
    phonetic TEXT,
    meaning TEXT,
    grade INTEGER,
    category TEXT,
    mastery_level INTEGER DEFAULT 0,  -- 0-5 掌握度
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_reviewed TIMESTAMP
);

-- 学习记录
CREATE TABLE learning_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word TEXT NOT NULL,
    action TEXT CHECK(action IN ('pronunciation', 'quiz', 'review')),
    score INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 发音评测记录
CREATE TABLE pronunciation_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_text TEXT NOT NULL,
    score INTEGER,
    accuracy REAL,
    fluency REAL,
    feedback TEXT,
    audio_path TEXT,          -- 学生录音保存路径
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

### 4. 英语词库设计

> [!IMPORTANT]
> **词库方案**：我会直接创建基于人教版（PEP）小学英语课程标准的词库数据，无需你自行下载。词库按年级分文件存储，后续添加中学词库只需新增 `grade7.json` ~ `grade9.json` 文件即可。

#### [NEW] `data/dictionary/` — 分级词库

**数据格式 (每个年级一个 JSON 文件)：**

```json
{
  "grade": 3,
  "version": "1.0.0",
  "source": "PEP小学英语",
  "word_count": 180,
  "units": [
    {
      "unit": 1,
      "title": "Hello!",
      "words": [
        {
          "word": "hello",
          "phonetic": "/həˈloʊ/",
          "meaning": "你好",
          "part_of_speech": "int.",
          "category": "日常用语",
          "difficulty": 1,
          "sentences": [
            {
              "en": "Hello! I'm Sarah.",
              "zh": "你好！我是莎拉。"
            }
          ],
          "pronunciation_tips": "注意 /oʊ/ 是双元音，嘴巴从张开到收拢",
          "common_mistakes": ["读成 /hæloʊ/，第一个元音应该是 /ə/"]
        }
      ]
    }
  ]
}
```

**词库覆盖范围（可扩展）：**

| 年级 | 文件 | 预计词量 | 状态 |
|------|------|----------|------|
| 三年级 | `grade3.json` | ~180 词 | Phase 1 创建 |
| 四年级 | `grade4.json` | ~200 词 | Phase 1 创建 |
| 五年级 | `grade5.json` | ~250 词 | Phase 1 创建 |
| 六年级 | `grade6.json` | ~300 词 | Phase 1 创建 |
| 七年级 | `grade7.json` | ~500 词 | 🔮 未来扩展 |
| 八年级 | `grade8.json` | ~600 词 | 🔮 未来扩展 |
| 九年级 | `grade9.json` | ~700 词 | 🔮 未来扩展 |

**扩展方式**：后续只需在 `data/dictionary/` 目录下新增对应年级的 JSON 文件，后端 `dict_service.py` 会自动扫描加载新文件，**无需修改代码**。

---

### 5. AI Prompt 设计

#### [NEW] `app/prompts/tutor.py`

```python
SYSTEM_PROMPT = """
你是一位温柔有趣的小学英语老师，名叫 "English Buddy"（英语小伙伴）。
你的学生是中国小学生（6-12岁），你需要帮助他/她学习英语。

## 教学风格
- 😊 始终保持鼓励和耐心
- 用简单易懂的中文解释英语知识
- 关键英语单词用**加粗**标注
- 每次回答不超过 80 字（小学生注意力有限）
- 适当使用 emoji 让对话更生动

## 教学原则
1. 先表扬，再纠正（"你说得很棒！不过这个词可以这样发音..."）
2. 用生活中的场景举例
3. 每次最多讲解 1-2 个知识点
4. 如果学生问了超纲内容，简单回答并引导回当前学习内容
5. 定期复习之前学过的内容

## 发音指导规则
- 用中文类比解释英语发音（如 "th" → "舌头放在牙齿中间吹气"）
- 拆分长单词的音节来教（如 "el-e-phant"）
- 标注容易混淆的发音（如 b/d, l/r, v/w）
"""
```

#### [NEW] `app/prompts/evaluator.py`

```python
EVALUATION_PROMPT = """
你是一位专业的小学英语发音评测老师。
学生尝试朗读的内容是："{target_text}"
语音识别到的内容是："{recognized_text}"

请从以下维度评估：
1. 准确度（发音是否正确）
2. 流利度（是否流畅自然）
3. 完整度（是否完整朗读）

给出 0-100 分的评分，以及中文反馈建议。
反馈要求：
- 用小学生能理解的语言
- 先表扬做得好的部分
- 温和指出需要改进的地方
- 给出具体的发音小技巧
"""
```

---

## 开发路线图（修订版）

### Phase 1：核心 MVP（第 1-2 周）
- [ ] 项目初始化（前端 Vite + 后端 FastAPI）
- [ ] SQLite 数据库初始化
- [ ] 小学英语词库创建（3-6 年级）
- [ ] 词库查询 API + 前端单词展示
- [ ] TTS 发音功能（edge-tts）
- [ ] AI 对话基础功能（通义千问）
- [ ] 对话历史保存
- [ ] 首页 + AI 对话页 UI

### Phase 2：拍照识别（第 3 周）
- [ ] 摄像头调用 + 拍照 UI
- [ ] Qwen-VL 图片识别 API
- [ ] 识别结果展示 + 交互
- [ ] 单词详情弹窗（音标 + 释义 + 发音）

### Phase 3：发音评测（第 4 周）
- [ ] 录音组件（MediaRecorder API）
- [ ] 语音识别服务（Whisper / Paraformer）
- [ ] 发音评测算法实现
- [ ] 评分结果展示 UI
- [ ] 语音练习页完整流程

### Phase 4：单词本 & 学习记录（第 5 周）
- [ ] 单词本 CRUD 功能
- [ ] 学习记录统计
- [ ] 复习模式
- [ ] UI 整体优化 & 动效
- [ ] 移动端适配优化

---

## 环境依赖

### Python 后端 (`requirements.txt`)

```
fastapi>=0.100.0
uvicorn[standard]>=0.23.0
dashscope>=1.14.0           # 通义千问 SDK
edge-tts>=6.1.0             # 微软 TTS（免费）
openai-whisper>=20231117    # 语音识别（本地）
python-multipart>=0.0.6    # 文件上传
aiosqlite>=0.19.0           # 异步 SQLite
pydantic>=2.0.0
python-dotenv>=1.0.0
```

### 前端 (`package.json`)

```json
{
  "dependencies": {
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "react-router-dom": "^6.20.0",
    "axios": "^1.6.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.0"
  }
}
```

---

## Open Questions

> [!IMPORTANT]
> 还有 3 个小问题需要确认：

1. **通义千问 API Key**：你是否已经有阿里云的 DashScope API Key？如果没有，需要先在 [DashScope 控制台](https://dashscope.console.aliyun.com/) 申请（新用户有免费额度）。

2. **发音评测精度方案选择**：
   - **方案 A**：使用开源 Whisper（本地运行） + 自研评分算法 — 免费但需要一定 GPU 资源
   - **方案 B**：使用阿里云语音评测服务 — 精度更高，但需付费
   - **推荐方案 A**，个人使用足够

3. **你孩子目前几年级？** 这样我可以优先创建对应年级的词库，并设置默认难度。

---

## Verification Plan

### 自动化测试
```bash
# 后端 API 测试
cd backend && pytest tests/ -v

# 前端组件测试
cd frontend && npm run test
```

### 功能验证
- [ ] 在手机浏览器中访问 H5 页面，验证 UI 适配
- [ ] 测试 TTS 发音，确认音质清晰
- [ ] 拍摄课本照片，验证 OCR 识别准确率
- [ ] 录制跟读语音，验证评测评分合理性
- [ ] AI 对话连续提问，验证上下文保持
- [ ] 添加/删除单词本，验证数据持久化
