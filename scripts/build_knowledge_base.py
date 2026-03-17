import os
from rag_modules.document_loader import load_and_split_document
from rag_modules.vector_store import create_vector_store

data_dir = "../data"
persist_dir = "../chroma_db"

all_docs = []
for file in os.listdir(data_dir):
    file_path = os.path.join(data_dir, file)
    if os.path.isfile(file_path):
        try:
            docs = load_and_split_document(file_path)
            all_docs.extend(docs)
        except Exception as e:
            print(f"❌ 处理 {file} 失败: {e}")

if all_docs:
    create_vector_store(all_docs, persist_dir)
    print("✅ 知识库构建完成")
else:
    print("⚠️ 没有成功加载任何文档")