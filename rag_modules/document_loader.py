import os
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredWordDocumentLoader,
    UnstructuredExcelLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter

def load_document(file_path):
    """根据文件扩展名自动选择加载器"""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        loader = PyPDFLoader(file_path)
    elif ext in ['.docx', '.doc']:
        loader = UnstructuredWordDocumentLoader(file_path)
    elif ext in ['.xlsx', '.xls']:
        loader = UnstructuredExcelLoader(file_path)
    elif ext == '.txt':
        loader = TextLoader(file_path, encoding='utf-8')
    else:
        raise ValueError(f"不支持的文件格式: {ext}")
    return loader.load()

def load_and_split_document(file_path, chunk_size=500, chunk_overlap=50):
    """加载并切分单个文档（支持多格式）"""
    print(f"📄 正在加载: {file_path}")
    documents = load_document(file_path)
    print(f"✅ 加载了 {len(documents)} 个部分")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", "。", "；", "，", " ", ""]
    )

    split_docs = text_splitter.split_documents(documents)
    print(f"✅ 切分成 {len(split_docs)} 个文本块")
    return split_docs