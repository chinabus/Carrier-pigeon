import json
import requests
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod

class LLMClient(ABC):
    @abstractmethod
    async def extract_ontology(self, text: str) -> Dict[str, Any]:
        pass

class OllamaClient(LLMClient):
    def __init__(self, base_url: str, model: str):
        self.base_url = base_url
        self.model = model

    async def extract_ontology(self, text: str) -> Dict[str, Any]:
        prompt = f"""
        请从以下文本中提取实体和它们之间的关系。返回格式为JSON：

        文本: {text}

        提取要求：
        1. 识别文本中的重要实体（如人物、地点、组织、概念等）
        2. 识别实体之间的关系
        3. 为每个实体和关系提供描述
        4. 为每个实体和关系提供置信度分数（0-1之间）
        5. 提供证据片段支持提取结果

        返回格式：
        {{
          "entities": [
            {{
              "name": "实体名称",
              "type": "实体类型",
              "description": "实体描述",
              "confidence": 0.9,
              "evidence": "支持证据文本片段"
            }}
          ],
          "relationships": [
            {{
              "source_entity_id": "源实体ID",
              "target_entity_id": "目标实体ID",
              "relationship_type": "关系类型",
              "description": "关系描述",
              "confidence": 0.85,
              "evidence": "支持证据文本片段"
            }}
          ]
        }}

        请严格按照上述JSON格式返回结果。
        """
        
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "format": "json",
            "stream": False
        }
        
        response = requests.post(url, json=payload)
        response.raise_for_status()
        
        result = response.json()
        
        # 解析响应中的JSON部分
        response_text = result.get("response", "")
        
        # 尝试解析JSON
        try:
            # 如果响应包含完整的JSON对象，则直接使用
            if response_text.strip().startswith('{'):
                return json.loads(response_text)
            else:
                # 如果响应是完整消息的一部分，尝试提取JSON部分
                start_idx = response_text.find('{')
                end_idx = response_text.rfind('}') + 1
                if start_idx != -1 and end_idx != 0:
                    json_str = response_text[start_idx:end_idx]
                    return json.loads(json_str)
        except json.JSONDecodeError:
            # 如果无法解析JSON，返回空结果
            print(f"Warning: Could not parse JSON from LLM response: {response_text}")
            return {"entities": [], "relationships": []}
        
        return {"entities": [], "relationships": []}

class OpenAIClient(LLMClient):
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    async def extract_ontology(self, text: str) -> Dict[str, Any]:
        # 这里将实现OpenAI客户端
        # 暂时返回模拟结果
        return {"entities": [], "relationships": []}

class QwenClient(LLMClient):
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    async def extract_ontology(self, text: str) -> Dict[str, Any]:
        # 这里将实现通义千问客户端
        # 暂时返回模拟结果
        return {"entities": [], "relationships": []}

def create_llm_client(provider: str, **kwargs) -> LLMClient:
    if provider == "ollama":
        return OllamaClient(kwargs.get("base_url"), kwargs.get("model"))
    elif provider == "openai":
        return OpenAIClient(kwargs.get("api_key"), kwargs.get("model"))
    elif provider == "qwen":
        return QwenClient(kwargs.get("api_key"), kwargs.get("model"))
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")