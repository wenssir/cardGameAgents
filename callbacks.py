# callbacks.py

import json
from typing import Any, Dict, List
from langchain_core.callbacks.base import BaseCallbackHandler
from langchain_core.outputs import LLMResult, ChatGenerationChunk

class TokenUsageCallbackHandler(BaseCallbackHandler):
    """一个用于捕获和累加LLM Token使用量的回调处理器。"""

    def __init__(self) -> None:
        super().__init__()
        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.total_tokens = 0

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        """在LLM调用结束时触发。"""
        
        # 调试打印，显示原始响应结构
        # print(f"\n[Callback Debug] Generations: {response.generations}")

        prompt_tokens = 0
        completion_tokens = 0

        # 方案A: 尝试从Google GenAI的ChatGenerationChunk的message属性中获取
        try:
            if response.generations:
                gen_chunk = response.generations[0][0]
                # *** THE CORRECT PATH ***
                if isinstance(gen_chunk, ChatGenerationChunk) and hasattr(gen_chunk, 'message') and gen_chunk.message.usage_metadata is not None:
                    usage = gen_chunk.message.usage_metadata
                    prompt_tokens = usage.get("input_tokens", 0)
                    completion_tokens = usage.get("output_tokens", 0)
        except (KeyError, IndexError, AttributeError) as e:
            # 如果结构不匹配，静默失败，继续尝试方案B
            pass

        # 方案B: 尝试从通用的llm_output结构中获取 (兼容OpenAI等)
        if prompt_tokens == 0 and completion_tokens == 0: 
            if response.llm_output and 'token_usage' in response.llm_output:
                token_usage = response.llm_output['token_usage']
                prompt_tokens = token_usage.get('prompt_tokens', 0)
                completion_tokens = token_usage.get('completion_tokens', 0)

        # 累加到处理器实例的计数器中
        if prompt_tokens > 0 or completion_tokens > 0:
            self.prompt_tokens += prompt_tokens
            self.completion_tokens += completion_tokens
            self.total_tokens += prompt_tokens + completion_tokens
            
            # 打印单次调用的消耗
            print(f"\n--- LLM Call Token Usage ---")
            print(f"Prompt: {prompt_tokens} tokens")
            print(f"Completion: {completion_tokens} tokens")
            print(f"--------------------------")
