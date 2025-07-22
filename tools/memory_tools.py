# tools/memory_tools.py

import os
import uuid
import chromadb
from langchain_google_genai import GoogleGenerativeAIEmbeddings

# 临时的基类，因为我们删除了 tools.py
class BaseTool:
    def __init__(self, name, description):
        self.name = name
        self.description = description
    def use(self, *args, **kwargs):
        raise NotImplementedError

# --- 全局变量，用于存储延迟初始化的对象 ---
client = None
embedding_model = None
collection = None
_is_initialized = False

def initialize_vector_memory():
    """
    延迟初始化向量数据库和Embedding模型。
    使用全局变量确保这个过程只执行一次。
    """
    global client, embedding_model, collection, _is_initialized
    if _is_initialized:
        return

    print("--- Initializing Vector Memory (ChromaDB) for the first time ---")

    # 1. 初始化ChromaDB客户端
    client = chromadb.PersistentClient(path=".chroma")

    # 2. 初始化Google Embedding模型
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        raise ValueError("GOOGLE_API_KEY environment variable not set or is a placeholder!")
    embedding_model = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=api_key)

    # 3. 获取或创建ChromaDB集合
    COLLECTION_NAME = "agent_long_term_memory"
    collection = client.get_or_create_collection(name=COLLECTION_NAME)
    
    _is_initialized = True

# --- 向量数据库工具定义 ---

class RememberTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="remember_this",
            description="将一段重要的信息保存到你的向量长期记忆中。"
        )

    def use(self, info: str) -> str:
        initialize_vector_memory() # 确保在使用前已初始化
        if not info: return "错误：需要提供信息。"
        try:
            vector = embedding_model.embed_query(info)
            collection.add(embeddings=[vector], documents=[info], ids=[str(uuid.uuid4())])
            return f"成功记住了信息: '{info}'"
        except Exception as e:
            return f"保存向量记忆时出错: {e}"

class RecallTool(BaseTool):
    def __init__(self):
        super().__init__(
            name="recall_memory",
            description="从你的向量长期记忆中进行语义搜索。"
        )

    def use(self, query: str, n_results: int = 3) -> str:
        initialize_vector_memory() # 确保在使用前已初始化
        if not query: return "错误：需要提供查询内容。"
        try:
            query_vector = embedding_model.embed_query(query)
            results = collection.query(query_embeddings=[query_vector], n_results=n_results)
            documents = results.get('documents')
            if not documents or not documents[0]:
                return "在我的长期记忆中没有找到与此语义相关的信息。"
            found_memories = "\n- ".join(documents[0])
            return f"从我的长期记忆中找到以下最相关的几条信息:\n- {found_memories}"
        except Exception as e:
            return f"读取向量记忆时出错: {e}"