import yaml
from pydantic import BaseModel
from typing import Optional
from pathlib import Path

class DatabaseConfig(BaseModel):
    uri: str
    username: str
    password: str

class OllamaConfig(BaseModel):
    base_url: str
    model: str

class OpenAIConfig(BaseModel):
    api_key: str
    model: str

class QwenConfig(BaseModel):
    api_key: str
    model: str

class LLMConfig(BaseModel):
    provider: str
    ollama: OllamaConfig
    openai: Optional[OpenAIConfig] = None
    qwen: Optional[QwenConfig] = None

class ValidationConfig(BaseModel):
    confidence_threshold: float
    human_in_loop: bool
    auto_approve_threshold: float

class ExtractionConfig(BaseModel):
    max_entities_per_batch: int
    max_relationships_per_batch: int
    enable_evidence_tracing: bool

class Settings(BaseModel):
    database: DatabaseConfig
    llm: LLMConfig
    validation: ValidationConfig
    extraction: ExtractionConfig

def load_config(config_path: str = "./config.yaml") -> Settings:
    """加载配置文件"""
    with open(config_path, 'r', encoding='utf-8') as f:
        config_data = yaml.safe_load(f)
    
    return Settings(**config_data)

# 创建全局配置实例
settings = load_config()