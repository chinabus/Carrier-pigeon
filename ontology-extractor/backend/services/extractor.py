import asyncio
from typing import Dict, Any, List
from .llm_client import create_llm_client
from ..config import settings
from ..models import Entity, Relationship, Ontology
import uuid

class OntologyExtractor:
    def __init__(self, graph_store):
        self.graph_store = graph_store
        self.llm_client = create_llm_client(
            settings.llm.provider,
            **self._get_llm_config()
        )
        
    def _get_llm_config(self) -> Dict[str, Any]:
        """获取LLM配置"""
        if settings.llm.provider == "ollama":
            return {
                "base_url": settings.llm.ollama.base_url,
                "model": settings.llm.ollama.model
            }
        elif settings.llm.provider == "openai":
            return {
                "api_key": settings.llm.openai.api_key,
                "model": settings.llm.openai.model
            }
        elif settings.llm.provider == "qwen":
            return {
                "api_key": settings.llm.qwen.api_key,
                "model": settings.llm.qwen.model
            }
        return {}
    
    async def extract_from_document(self, document_id: str, content: str, source_type: str) -> Dict[str, Any]:
        """从文档中提取本体"""
        # 调用LLM进行本体提取
        extraction_result = await self.llm_client.extract_ontology(content)
        
        entities = extraction_result.get("entities", [])
        relationships = extraction_result.get("relationships", [])
        
        # 为实体和关系添加唯一ID
        for entity in entities:
            if 'id' not in entity:
                entity['id'] = str(uuid.uuid4())
                
        for relationship in relationships:
            if 'id' not in relationship:
                relationship['id'] = str(uuid.uuid4())
        
        # 根据置信度过滤
        filtered_entities = [
            entity for entity in entities 
            if entity.get('confidence', 0) >= settings.validation.confidence_threshold
        ]
        
        filtered_relationships = [
            relationship for relationship in relationships
            if relationship.get('confidence', 0) >= settings.validation.confidence_threshold
        ]
        
        # 保存到图数据库
        await self.graph_store.save_ontology(filtered_entities, filtered_relationships)
        
        return {
            "document_id": document_id,
            "entities_extracted": len(filtered_entities),
            "relationships_extracted": len(filtered_relationships),
            "entities": filtered_entities,
            "relationships": filtered_relationships,
            "requires_validation": settings.validation.human_in_loop
        }
    
    async def batch_extract(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """批量提取"""
        results = []
        for doc in documents:
            result = await self.extract_from_document(
                doc['id'], 
                doc['content'], 
                doc['source_type']
            )
            results.append(result)
        return results