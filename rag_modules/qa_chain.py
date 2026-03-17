import os
import sys
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from sentence_transformers import CrossEncoder
from rank_bm25 import BM25Okapi
from langchain_core.documents import Document
import jieba  # 启用 jieba 分词

# ===== 本地重排模型路径（请根据你的实际路径修改）=====
LOCAL_RERANKER_PATH = "./local_models/bge-reranker-base/BAAI/bge-reranker-base"
try:
    reranker = CrossEncoder(LOCAL_RERANKER_PATH)
    print("✅ 重排模型本地加载成功")
except Exception as e:
    print(f"⚠️ 重排模型加载失败: {e}，将使用原始顺序", file=sys.stderr)
    reranker = None
# =================================================

def create_qa_chain(vector_store):
    llm = ChatOpenAI(
        model="deepseek-chat",
        temperature=0.1,
        openai_api_key=os.environ.get('DEEPSEEK_API_KEY'),
        openai_api_base="https://api.deepseek.com/v1",
        max_tokens=2000
    )

    # ---- 构建 BM25 索引（只需执行一次） ----
    all_docs_data = vector_store.get()  # 获取所有文档
    # Chroma 的 get() 返回的字典中，文档内容在 'documents' 键下，元数据在 'metadatas' 下
    doc_texts = all_docs_data['documents']
    doc_metadatas = all_docs_data['metadatas']
    # 使用 jieba 对每个文档进行分词
    tokenized_corpus = [list(jieba.cut(doc)) for doc in doc_texts]
    bm25 = BM25Okapi(tokenized_corpus)
    # ---------------------------------------

    def qa_chain(question):
        # 1. 向量检索（取前20个）
        docs_vec = vector_store.similarity_search(question, k=20)

        # 2. BM25 检索（取前20个）
        tokenized_query = list(jieba.cut(question))  # 对问题分词
        bm25_scores = bm25.get_scores(tokenized_query)
        top_indices = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:20]
        docs_bm25 = [Document(page_content=doc_texts[i], metadata=doc_metadatas[i]) for i in top_indices]

        # 3. 合并去重（根据文档内容去重）
        seen = set()
        all_docs = []
        for doc in docs_vec + docs_bm25:
            if doc.page_content not in seen:
                seen.add(doc.page_content)
                all_docs.append(doc)

        # 4. 重排（如果可用）
        if reranker is not None:
            pairs = [(question, doc.page_content) for doc in all_docs]
            scores = reranker.predict(pairs)
            scored_docs = sorted(zip(all_docs, scores), key=lambda x: x[1], reverse=True)
            top_docs = [doc for doc, _ in scored_docs[:3]]
        else:
            top_docs = all_docs[:3]

        # 5. 构建上下文
        context = "\n\n".join([doc.page_content for doc in top_docs])
        prompt = f"""请根据以下资料回答问题。如果资料里没有相关信息，就说不知道。

资料：
{context}

问题：{question}
"""
        response = llm.invoke([HumanMessage(content=prompt)])
        answer = response.content

        return {
            "answer": answer,
            "source_documents": top_docs
        }

    return qa_chain