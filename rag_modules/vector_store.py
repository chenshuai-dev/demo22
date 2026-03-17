"""
向量数据库模块 - 完全离线版
"""
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# 本地模型绝对路径（请根据你的实际路径确认）
LOCAL_MODEL_PATH = "D:/Users/陈帅/PycharmProjects/pythonProject1/local_models/all-MiniLM-L6-v2"

embeddings = HuggingFaceEmbeddings(
    model_name=LOCAL_MODEL_PATH,
    model_kwargs={'device': 'cpu'}
)

def create_vector_store(documents, persist_directory="./chroma_db"):
    vector_store = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        persist_directory=persist_directory
    )
    vector_store.persist()
    return vector_store

def load_vector_store(persist_directory="./chroma_db"):
    vector_store = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings
    )
    return vector_store