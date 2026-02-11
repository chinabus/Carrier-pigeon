import os
import uuid
import asyncio
from datetime import datetime
from typing import Optional, Dict, Any, List
from pathlib import Path
import hashlib

class FileManager:
    def __init__(self, storage_path: str = "./uploads"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
    async def upload_file(self, file) -> Dict[str, Any]:
        """上传文件"""
        file_id = str(uuid.uuid4())
        filename = file.filename
        content_type = file.content_type
        
        # 计算文件大小
        file_content = await file.read()
        file_size = len(file_content)
        
        # 生成存储路径
        file_path = self.storage_path / f"{file_id}_{filename}"
        
        # 保存文件
        with open(file_path, "wb") as f:
            f.write(file_content)
            
        return {
            "file_id": file_id,
            "filename": filename,
            "content_type": content_type,
            "size": file_size,
            "message": "File uploaded successfully"
        }
    
    async def list_files(self) -> List[Dict[str, Any]]:
        """列出所有文件"""
        files = []
        for file_path in self.storage_path.iterdir():
            if file_path.is_file():
                # 解析文件ID和原始名称
                parts = file_path.name.split('_', 1)
                if len(parts) == 2:
                    file_id, original_name = parts[0], parts[1]
                    
                    stat = file_path.stat()
                    files.append({
                        "id": file_id,
                        "filename": original_name,
                        "size": stat.st_size,
                        "upload_date": datetime.fromtimestamp(stat.st_mtime),
                        "status": "processed"  # 简化处理状态
                    })
        return files
    
    async def get_file(self, file_id: str) -> Optional[Path]:
        """获取文件路径"""
        for file_path in self.storage_path.iterdir():
            if file_path.is_file() and file_path.name.startswith(f"{file_id}_"):
                return file_path
        return None
    
    async def delete_file(self, file_id: str) -> bool:
        """删除文件"""
        file_path = await self.get_file(file_id)
        if file_path and file_path.exists():
            file_path.unlink()
            return True
        return False
    
    async def read_file_content(self, file_id: str) -> Optional[str]:
        """读取文件内容"""
        file_path = await self.get_file(file_id)
        if file_path:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        return None