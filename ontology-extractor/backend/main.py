from fastapi import FastAPI, HTTPException, Depends, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import logging
from typing import List, Optional

from .config import settings
from .models import (
    Document, Ontology, ExtractionRequest, ValidationRequest, 
    FileUploadResponse, OntologyResponse
)
from .services.file_mgr import FileManager
from .services.extractor import OntologyExtractor
from .services.graph_store import GraphStore
from .services.validator import Validator

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Ontology Extractor API", version="1.0.0")

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化服务组件
file_manager = FileManager()
graph_store = GraphStore()
extractor = OntologyExtractor(graph_store)
validator = Validator()

# API端点

@app.get("/")
def read_root():
    return {"message": "Ontology Extractor API is running!"}

# 文件管理API
@app.post("/files/upload", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)):
    try:
        file_info = await file_manager.upload_file(file)
        return FileUploadResponse(**file_info)
    except Exception as e:
        logger.error(f"Error uploading file: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/list")
async def list_files():
    try:
        files = await file_manager.list_files()
        return files
    except Exception as e:
        logger.error(f"Error listing files: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/files/{file_id}")
async def delete_file(file_id: str):
    try:
        await file_manager.delete_file(file_id)
        return {"message": "File deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting file: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 本体提取API
@app.post("/extract")
async def extract_ontology(request: ExtractionRequest):
    try:
        result = await extractor.extract_from_document(
            document_id=request.document_id,
            content=request.content,
            source_type=request.source_type
        )
        return result
    except Exception as e:
        logger.error(f"Error extracting ontology: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 本体验证API
@app.post("/validate")
async def validate_ontology(request: ValidationRequest):
    try:
        result = await validator.validate_extractions(request.extractions)
        return result
    except Exception as e:
        logger.error(f"Error validating ontology: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 本体管理API
@app.get("/ontology")
async def get_ontology():
    try:
        result = await graph_store.get_all_ontology()
        return result
    except Exception as e:
        logger.error(f"Error retrieving ontology: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ontology/search")
async def search_ontology(query: str):
    try:
        result = await graph_store.search_ontology(query)
        return result
    except Exception as e:
        logger.error(f"Error searching ontology: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/ontology/{entity_id}")
async def delete_entity(entity_id: str):
    try:
        await graph_store.delete_entity(entity_id)
        return {"message": "Entity deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting entity: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)