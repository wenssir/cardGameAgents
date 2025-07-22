# chat/chatSession.py

import os
from typing import Optional, List, Dict, Tuple

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage

class ChatSession:
    """
    一个封装了与Google Generative AI模型交互的会话类。
    它现在具备自动上下文压缩功能，以处理长期对话。
    """

    def __init__(self, 
                 api_key: Optional[str] = None, 
                 model: str = "gemini-2.5-flash", 
                 temperature: float = 0.7, 
                 system_prompt: Optional[str] = None,
                 max_history_messages: int = 20, # 10轮对话 = 20条消息
                 max_history_chars: int = 10000):
        """
        初始化ChatSession。

        Args:
            api_key (Optional[str]): 您的Google API密钥。
            model (str): 要使用的模型名称。
            temperature (float): 控制模型创造性的温度参数。
            system_prompt (Optional[str]): 一个可选的系统级指令。
            max_history_messages (int): 触发压缩的历史消息数量阈值。
            max_history_chars (int): 触发压缩的历史字符数阈值。
        """
        if not api_key:
            api_key = os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("API key is not provided and not found in environment variables.")

        self.model = ChatGoogleGenerativeAI(
            model=model,
            temperature=temperature,
            google_api_key=api_key
        )
        self.system_prompt = system_prompt
        self.max_history_messages = max_history_messages
        self.max_history_chars = max_history_chars
        self.history: List[BaseMessage] = []
        if self.system_prompt:
            self.history.append(SystemMessage(content=self.system_prompt))

    def _summarize_history(self) -> str:
        """使用LLM来摘要当前的历史记录。"""
        print("\n--- [ChatSession] Compressing history... ---")
        history_text = "\n".join([f"{msg.type}: {msg.content}" for msg in self.history])
        
        summarization_prompt = f"""Please summarize the following conversation into a concise paragraph. 
        This summary will be used as the context for a continuing conversation. 
        Focus on key facts, decisions, and the overall state of the dialogue.
        
        CONVERSATION TO SUMMARIZE:
        ---
        {history_text}
        ---
        
        CONCISE SUMMARY:"""

        # 使用一个新的临时模型实例进行摘要，避免干扰主会话状态
        summarizer = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=self.model.google_api_key)
        summary = summarizer.invoke(summarization_prompt).content
        if isinstance(summary, str):
            print(f"--- [ChatSession] Compression complete. ---\n")
            return summary
        return "(Summary could not be generated)"

    def _compress_history(self):
        """执行历史压缩。"""
        summary = self._summarize_history()
        self.clear_history()
        # 将摘要作为AI消息添加，以代表过去的对话
        self.history.append(AIMessage(content=f"Summary of the previous conversation: {summary}"))

    def send_message(self, message: str) -> Tuple[str, bool]:
        """
        向大模型发送消息并获取回复。
        在发送前会检查是否需要压缩历史记录。

        Args:
            message (str): 您要发送给用户的消息。

        Returns:
            Tuple[str, bool]: 一个元组，包含模型回复和是否执行了压缩的布尔值。
        """
        # 检查是否需要压缩
        history_chars = sum(len(msg.content) for msg in self.history)
        compression_needed = (
            len(self.history) >= self.max_history_messages or 
            history_chars >= self.max_history_chars
        )
        
        if compression_needed:
            self._compress_history()

        self.history.append(HumanMessage(content=message))
        
        try:
            response = self.model.invoke(self.history)
            ai_response = response.content
            if isinstance(ai_response, str):
                self.history.append(AIMessage(content=ai_response))
                return ai_response, compression_needed
            else:
                return str(ai_response), compression_needed
        except Exception as e:
            self.history.pop()
            return f"An error occurred: {e}", compression_needed

    def get_history(self) -> List[Dict[str, str]]:
        """
        获取当前的对话历史。
        """
        return [{"type": msg.type, "content": msg.content} for msg in self.history]

    def clear_history(self):
        """
        清除当前的对话历史，但保留系统提示。
        """
        self.history = []
        if self.system_prompt:
            self.history.append(SystemMessage(content=self.system_prompt))
