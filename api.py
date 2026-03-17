# api.py
import os
import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# 导入你的核心模块
from rag_modules.vector_store import load_vector_store
from rag_modules.qa_chain import create_qa_chain
from agent_modules.react_agent import ReActAgent
from langchain_core.tools import Tool
from tools.weather import get_weather
from tools.calculator import calculate

# ---------- 初始化（只执行一次）----------
print("正在加载模型，请稍候...")
vector_store = load_vector_store("./chroma_db")
qa_chain = create_qa_chain(vector_store)          # RAG 问答函数

tools = [
    Tool(name="Weather", func=get_weather, description="输入城市名，返回天气"),
    Tool(name="Calculator", func=calculate, description="输入数学表达式，如 3+2"),
]
agent = ReActAgent(tools=tools)                    # Agent 执行器
# -----------------------------------------

app = FastAPI(title="AI智能伴侣 API", description="支持 RAG 和 Agent 模式", version="1.0")

# 定义请求体格式
class QueryRequest(BaseModel):
    text: str = Field(..., description="用户输入的问题")
    mode: str = Field("rag", description="模式：rag 或 agent")

@app.post("/ask")
def ask(request: QueryRequest):
    """根据问题返回答案"""
    if request.mode == "rag":
        result = qa_chain(request.text)
        return {
            "answer": result["answer"],
            "sources": [doc.page_content[:100] for doc in result["source_documents"][:2]]
        }
    elif request.mode == "agent":
        answer = agent.run(request.text)
        return {"answer": answer}
    else:
        raise HTTPException(status_code=400, detail="mode 必须是 rag 或 agent")

@app.get("/")
def root():
    return {"message": "AI智能伴侣 API 已启动，访问 /docs 查看文档"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)