from neo4j import AsyncGraphDatabase
from typing import Dict, Any, List, Optional
from ..config import settings
import logging

logger = logging.getLogger(__name__)

class GraphStore:
    def __init__(self):
        self.uri = settings.database.neo4j.uri
        self.username = settings.database.neo4j.username
        self.password = settings.database.neo4j.password
        self.driver = None

    async def connect(self):
        """连接到Neo4j数据库"""
        try:
            self.driver = AsyncGraphDatabase.driver(self.uri, auth=(self.username, self.password))
            # 测试连接
            async with self.driver.session() as session:
                await session.run("RETURN 1")
            logger.info("Connected to Neo4j database successfully")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise

    async def close(self):
        """关闭数据库连接"""
        if self.driver:
            await self.driver.close()

    async def save_ontology(self, entities: List[Dict[str, Any]], relationships: List[Dict[str, Any]]):
        """保存本体到图数据库"""
        if not self.driver:
            await self.connect()

        async with self.driver.session() as session:
            # 清除现有数据（在实际应用中可能需要更精细的更新策略）
            await session.run("MATCH (n) DETACH DELETE n")
            
            # 创建实体节点
            for entity in entities:
                await session.run(
                    """
                    MERGE (e:Entity {id: $id})
                    SET e.name = $name, 
                        e.type = $type, 
                        e.description = $description,
                        e.confidence = $confidence,
                        e.evidence = $evidence
                    """,
                    id=entity.get('id', entity['name']),  # 使用name作为默认ID
                    name=entity['name'],
                    type=entity.get('type', 'Unknown'),
                    description=entity.get('description', ''),
                    confidence=entity.get('confidence', 0.0),
                    evidence=entity.get('evidence', '')
                )

            # 创建关系
            for rel in relationships:
                await session.run(
                    """
                    MATCH (source:Entity {id: $source_id})
                    MATCH (target:Entity {id: $target_id})
                    MERGE (source)-[r:RELATIONSHIP {type: $rel_type}]->(target)
                    SET r.description = $description,
                        r.confidence = $confidence,
                        r.evidence = $evidence
                    """,
                    source_id=rel['source_entity_id'],
                    target_id=rel['target_entity_id'],
                    rel_type=rel['relationship_type'],
                    description=rel.get('description', ''),
                    confidence=rel.get('confidence', 0.0),
                    evidence=rel.get('evidence', '')
                )

    async def get_all_ontology(self) -> Dict[str, Any]:
        """获取所有本体数据"""
        if not self.driver:
            await self.connect()

        async with self.driver.session() as session:
            # 获取所有实体
            entity_result = await session.run(
                "MATCH (e:Entity) RETURN e.id as id, e.name as name, e.type as type, "
                "e.description as description, e.confidence as confidence, e.evidence as evidence"
            )
            entities = []
            async for record in entity_result:
                entities.append({
                    'id': record['id'],
                    'name': record['name'],
                    'type': record['type'],
                    'description': record['description'],
                    'confidence': record['confidence'],
                    'evidence': record['evidence']
                })

            # 获取所有关系
            rel_result = await session.run(
                "MATCH (source:Entity)-[r:RELATIONSHIP]->(target:Entity) "
                "RETURN source.id as source_id, target.id as target_id, "
                "r.type as type, r.description as description, "
                "r.confidence as confidence, r.evidence as evidence"
            )
            relationships = []
            async for record in rel_result:
                relationships.append({
                    'source_entity_id': record['source_id'],
                    'target_entity_id': record['target_id'],
                    'relationship_type': record['type'],
                    'description': record['description'],
                    'confidence': record['confidence'],
                    'evidence': record['evidence']
                })

            return {
                'entities': entities,
                'relationships': relationships,
                'total_entities': len(entities),
                'total_relationships': len(relationships)
            }

    async def search_ontology(self, query: str) -> Dict[str, Any]:
        """搜索本体数据"""
        if not self.driver:
            await self.connect()

        async with self.driver.session() as session:
            # 搜索匹配查询的实体
            entity_result = await session.run(
                "MATCH (e:Entity) WHERE toLower(e.name) CONTAINS toLower($query) "
                "OR toLower(e.description) CONTAINS toLower($query) "
                "RETURN e.id as id, e.name as name, e.type as type, "
                "e.description as description, e.confidence as confidence, e.evidence as evidence",
                query=query
            )
            entities = []
            async for record in entity_result:
                entities.append({
                    'id': record['id'],
                    'name': record['name'],
                    'type': record['type'],
                    'description': record['description'],
                    'confidence': record['confidence'],
                    'evidence': record['evidence']
                })

            # 获取相关的实体间关系
            if entities:
                entity_ids = [e['id'] for e in entities]
                rel_result = await session.run(
                    "MATCH (source:Entity)-[r:RELATIONSHIP]->(target:Entity) "
                    "WHERE source.id IN $entity_ids OR target.id IN $entity_ids "
                    "RETURN source.id as source_id, target.id as target_id, "
                    "r.type as type, r.description as description, "
                    "r.confidence as confidence, r.evidence as evidence",
                    entity_ids=entity_ids
                )
                relationships = []
                async for record in rel_result:
                    relationships.append({
                        'source_entity_id': record['source_id'],
                        'target_entity_id': record['target_id'],
                        'relationship_type': record['type'],
                        'description': record['description'],
                        'confidence': record['confidence'],
                        'evidence': record['evidence']
                    })
            else:
                relationships = []

            return {
                'entities': entities,
                'relationships': relationships,
                'total_entities': len(entities),
                'total_relationships': len(relationships)
            }

    async def delete_entity(self, entity_id: str) -> bool:
        """删除实体及其相关关系"""
        if not self.driver:
            await self.connect()

        async with self.driver.session() as session:
            # 删除指定实体及其关系
            result = await session.run(
                "MATCH (e:Entity {id: $id}) DETACH DELETE e RETURN count(e) as deleted_count",
                id=entity_id
            )
            record = await result.single()
            return record['deleted_count'] > 0 if record else False