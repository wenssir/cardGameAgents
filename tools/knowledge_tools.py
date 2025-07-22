# tools/knowledge_tools.py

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

# --- 全局变量与延迟初始化 ---

client = None
embedding_model = None
collection = None
_is_initialized = False

# 定义一个专门用于世界知识库的集合名称
KNOWLEDGE_COLLECTION_NAME = "world_knowledge_base"

def initialize_knowledge_base():
    """
    延迟初始化专门用于世界知识库的向量数据库。
    """
    global client, embedding_model, collection, _is_initialized
    if _is_initialized:
        return

    print(f"--- Initializing Knowledge Base (Collection: {KNOWLEDGE_COLLECTION_NAME}) ---")

    client = chromadb.PersistentClient(path=".chroma")
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "YOUR_API_KEY_HERE":
        raise ValueError("GOOGLE_API_KEY environment variable not set or is a placeholder!")
    embedding_model = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=api_key)
    collection = client.get_or_create_collection(name=KNOWLEDGE_COLLECTION_NAME)
    
    _is_initialized = True

# --- 知识库操作工具 ---

class AddKnowledgeTool(BaseTool):
    """将一条新的设定添加到世界知识库中。"""
    def __init__(self):
        super().__init__(
            name="add_knowledge",
            description="向世界知识库中添加一条新的、独立的信息或设定。例如：‘精灵族的平均寿命是1000年。’"
        )

    def use(self, text: str) -> str:
        initialize_knowledge_base()
        if not text: return "错误：需要提供文本内容才能添加。"
        try:
            vector = embedding_model.embed_query(text)
            # 使用文本本身作为ID，方便后续的更新和删除
            collection.add(embeddings=[vector], documents=[text], ids=[text])
            return f"成功将知识添加到世界知识库: '{text}'"
        except Exception as e:
            return f"添加知识时出错: {e}"

class QueryKnowledgeTool(BaseTool):
    """从世界知识库中查询信息。"""
    def __init__(self):
        super().__init__(
            name="query_knowledge",
            description="根据一个问题，从世界知识库中查询最相关的设定。例如：‘精灵能活多久？’"
        )

    def use(self, query: str, n_results: int = 5) -> str:
        initialize_knowledge_base()
        if not query: return "错误：需要提供问题才能查询。"
        try:
            query_vector = embedding_model.embed_query(query)
            results = collection.query(query_embeddings=[query_vector], n_results=n_results)
            documents = results.get('documents')
            if not documents or not documents[0]:
                return "在世界知识库中没有找到与此问题相关的信息。"
            found_knowledge = "\n- ".join(documents[0])
            return f"从世界知识_base中找到以下相关信息:\n- {found_knowledge}"
        except Exception as e:
            return f"查询知识时出错: {e}"

class UpdateKnowledgeTool(BaseTool):
    """更新一条已有的世界设定。"""
    def __init__(self):
        super().__init__(
            name="update_knowledge",
            description="更新或修改一条已经存在于世界知识库中的设定。你需要提供要被替换的‘旧的、完整的原文’和‘新的、完整的原文’。"
        )

    def use(self, old_text: str, new_text: str) -> str:
        initialize_knowledge_base()
        if not old_text or not new_text: return "错误：必须同时提供旧的原文和新的原文。"
        try:
            # 在ChromaDB中，更新操作是通过upsert实现的，它会覆盖具有相同ID的条目
            # 我们之前用文本本身作为ID，所以这能精确地替换掉旧的条目
            new_vector = embedding_model.embed_query(new_text)
            collection.upsert(embeddings=[new_vector], documents=[new_text], ids=[old_text])
            return f"成功更新了知识。旧：'{old_text}' -> 新：'{new_text}'"
        except Exception as e:
            return f"更新知识时出错: {e}"

