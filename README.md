# AI智能伴侣

一个基于大模型的智能对话系统，支持普通聊天、RAG知识问答、Agent工具调用三种模式。

## ✨ 功能特性
- **普通聊天**：自定义伴侣昵称和性格，流式输出
- **RAG知识问答**：基于《计算机组成原理》教材，精准回答专业课问题
- **Agent工具调用**：集成天气查询、数学计算工具
- **API封装**：提供RESTful接口，支持远程调用
- **检索优化**：混合检索（向量+BM25）+ 重排（CrossEncoder）

## 🛠️ 技术栈
- LangChain, Chroma, HuggingFace
- DeepSeek API, 智谱 GLM-4
- Streamlit, FastAPI, Docker

## 🚀 快速开始
1. 安装依赖：`pip install -r requirements.txt`
2. 运行Streamlit界面：`streamlit run 06ai智能伴侣RAG.py`
3. 运行API服务：`python api.py`，访问 `http://localhost:8000/docs`

## 📦 项目结构

```
demo22/
├── 06ai智能伴侣RAG.py          # Streamlit 主程序（聊天界面）
├── api.py                      # FastAPI 接口服务
├── requirements.txt            # 项目依赖清单
├── README.md                   # 本文档

├── scripts/                    # 辅助脚本
│   ├── build_knowledge_base.py # 构建知识库（扫描 data 下的文档）
│   └── download_reranker.py    # 下载重排模型（已执行）

├── rag_modules/                 # RAG 核心模块
│   ├── document_loader.py       # 加载并切分文档（支持多格式）
│   ├── vector_store.py           # 向量数据库操作（Chroma）
│   └── qa_chain.py               # RAG 问答链（含混合检索与重排）

├── agent_modules/                # Agent 模块
│   └── react_agent.py            # 自定义 ReAct Agent 实现

├── tools/                         # 工具函数
│   ├── weather.py                 # 天气查询工具
│   └── calculator.py              # 数学计算工具

├── chroma_db/                      # 向量数据库（自动生成）
├── data/                            # 原始文档存放处
├── local_models/                    # 本地模型文件
│   ├── all-MiniLM-L6-v2/            # 嵌入模型（可保留或删除）
│   └── bge-reranker-base/           # 重排模型
├── resources/                        # 静态资源（如图标）
├── sessions/                          # 会话历史（JSON 文件）
└── test/                              # 测试文件（可保留或删除）
```
🐳 Docker 部署
前端服务（Streamlit）
bash
# 构建镜像
docker build -t ai-streamlit -f Dockerfile.streamlit .

# 运行容器
docker run -p 8501:8501 ai-streamlit
访问 http://localhost:8501 即可打开应用。
后端 API（FastAPI）
bash
# 构建镜像
docker build -t ai-api -f Dockerfile.api .

# 运行容器
docker run -p 8000:8000 ai-api
访问 http://localhost:8000/docs 查看自动生成的 API 文档。

