# AI智能伴侣

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.55.0-ff4b4b)](https://streamlit.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.135.1-009688)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-✓-2496ED)](https://www.docker.com/)

一个基于大模型的智能对话系统，支持普通聊天、RAG知识问答、Agent工具调用三种模式。

## ✨ 功能特性

- **💬 普通聊天**：自定义伴侣昵称和性格，流式输出，支持多会话管理。
- **📚 RAG知识问答**：基于《计算机组成原理》教材，通过混合检索（向量+BM25）和重排优化，精准回答专业课问题。
- **🤖 Agent工具调用**：集成天气查询、数学计算工具，利用自定义ReAct Agent实现多轮自主决策。
- **🌐 API封装**：提供RESTful接口（FastAPI），支持远程调用和自动文档。
- **🐳 容器化部署**：提供Dockerfile，支持一键容器化部署。
- 
## 🛠️ 技术栈
| 领域 | 技术 |
| --- | --- |
| 前端界面 | Streamlit |
| 后端框架 | FastAPI, Uvicorn |
| 大模型集成 | DeepSeek API, 智谱 GLM-4 |
| RAG系统 | LangChain, Chroma, HuggingFace Embeddings |
| 检索优化 | 混合检索 (向量+BM25), 重排 (CrossEncoder) |
| Agent框架 | 自定义ReAct Agent |
| 工具封装 | LangChain Tools |
| 容器化 | Docker, Docker Compose |
## 🚀 快速开始

### 前置要求
- Python 3.10+
- 安装 [Docker](https://www.docker.com/)（可选，用于容器化运行）

### 1. 克隆仓库
```bash
git clone https://github.com/chenshuai-dev/demo22.git
cd demo22
```

### 2. 创建并激活虚拟环境（推荐）
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate
```

### 3. 安装依赖
```bash
pip install -r requirements.txt
```

### 4. 配置环境变量
复制 `.env.example` 为 `.env` 并填入你的 API Key：
```bash
cp .env.example .env
```
然后在 `.env` 中设置：
```ini
DEEPSEEK_API_KEY=你的deepseek_key
ZHIPUAI_API_KEY=你的zhipu_key
OPENWEATHER_API_KEY=你的openweather_key
```

### 5. 准备教材（可选，用于RAG模式）
将你的教材 PDF 放入 `data` 文件夹，然后运行以下命令构建知识库：
```bash
python scripts/build_knowledge_base.py
```

### 6. 运行应用

#### 启动 Streamlit 界面
```bash
streamlit run 06ai智能伴侣RAG.py
```
访问 `http://localhost:8501`

#### 启动 FastAPI 服务
```bash
python api.py
```
访问 `http://localhost:8000/docs` 查看自动生成的API文档。

## 🐳 Docker 部署

### 构建并运行 Streamlit 服务
```bash
docker build -t ai-streamlit -f Dockerfile.streamlit .
docker run -p 8501:8501 ai-streamlit
```

### 构建并运行 FastAPI 服务
```bash
docker build -t ai-api -f Dockerfile.api .
docker run -p 8000:8000 ai-api
```

### 使用 Docker Compose 同时启动两个服务（可选）
创建 `docker-compose.yml` 文件（可参考[官方文档](https://docs.docker.com/compose/)），然后运行：
```bash
docker-compose up
```

## 📁 项目结构

```
demo22/
├── 06ai智能伴侣RAG.py          # Streamlit主程序
├── api.py                      # FastAPI接口服务
├── requirements.txt            # 依赖清单
├── .env.example                # 环境变量示例
├── .gitignore                  # Git忽略文件
├── .dockerignore               # Docker忽略文件
├── Dockerfile.streamlit        # Streamlit容器化配置
├── Dockerfile.api               # FastAPI容器化配置
├── README.md                    # 本文档
│
├── rag_modules/                  # RAG核心模块
│   ├── document_loader.py       # 文档加载与切分
│   ├── vector_store.py          # 向量数据库操作
│   └── qa_chain.py              # RAG问答链（含混合检索+重排）
│
├── agent_modules/                # Agent模块
│   └── react_agent.py            # 自定义ReAct Agent
│
├── tools/                         # 工具函数
│   ├── weather.py                 # 天气查询
│   └── calculator.py              # 数学计算
│
├── scripts/                       # 辅助脚本
│   ├── build_knowledge_base.py    # 构建知识库
│   └── download_reranker.py       # 下载重排模型
│
├── data/                           # 原始文档（自行放入PDF，已忽略）
├── chroma_db/                       # 向量数据库（自动生成，已忽略）
├── local_models/                    # 本地模型文件（已忽略）
└── sessions/                        # 会话历史（已忽略）
```

## 📌 注意事项

- **API Key 安全**：请勿提交 `.env` 文件，它已被 `.gitignore` 忽略。
- **模型文件**：重排模型 `bge-reranker-base` 和嵌入模型 `all-MiniLM-L6-v2` 需要手动下载或通过脚本下载，已配置本地路径。
- **PDF 教材**：`data` 文件夹中的 PDF 不会上传，需要自行准备。

## 🤝 贡献

欢迎提交 Issue 或 Pull Request，一起改进这个项目！

## 📄 许可证

[MIT](LICENSE)