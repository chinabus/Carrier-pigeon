from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class Document(BaseModel):
    id: str
    filename: str
    content_type: str
    size: int
    upload_date: datetime
    status: str

class Entity(BaseModel):
    id: Optional[str] = None
    name: str
    type: str
    description: Optional[str] = None
    confidence: float
    evidence: Optional[str] = None
    properties: Optional[Dict[str, Any]] = None

class Relationship(BaseModel):
    id: Optional[str] = None
    source_entity_id: str
    target_entity_id: str
    relationship_type: str
    description: Optional[str] = None
    confidence: float
    evidence: Optional[str] = None
    properties: Optional[Dict[str, Any]] = None

class Ontology(BaseModel):
    entities: List[Entity]
    relationships: List[Relationship]

class ExtractionRequest(BaseModel):
    document_id: str
    content: str
    source_type: str  # pdf, txt, docx, etc.

class ValidationRequest(BaseModel):
    extractions: List[Dict[str, Any]]
    validation_result: bool
    validator_notes: Optional[str] = None

class FileUploadResponse(BaseModel):
    file_id: str
    filename: str
    content_type: str
    size: int
    message: str

class OntologyResponse(BaseModel):
    entities: List[Entity]
    relationships: List[Relationship]
    total_entities: int
    total_relationships: int
    extraction_date: datetime