from fastapi import APIRouter, Depends, HTTPException, Body, File, UploadFile
from typing import List, Dict, Optional
from pydantic import BaseModel
from app.config.config import Configuration, get_config
from app.embedding.code_indexer import CodeIndexer

router = APIRouter()

# Initialize code indexer (singleton pattern)
_indexer_instance: Optional[CodeIndexer] = None

def get_indexer(config: Configuration = Depends(get_config)) -> CodeIndexer:
    """Get or create code indexer instance"""
    global _indexer_instance
    if _indexer_instance is None:
        _indexer_instance = CodeIndexer(config)
    return _indexer_instance


class IndexFileRequest(BaseModel):
    file_path: str
    sync: bool = True


class IndexDirectoryRequest(BaseModel):
    directory_path: str
    extensions: List[str] = None
    sync: bool = True


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    filters: Dict = None


class DeleteRequest(BaseModel):
    file_path: str


@router.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@router.post("/index/file")
def index_file(
    request: IndexFileRequest,
    indexer: CodeIndexer = Depends(get_indexer)
):
    """
    Index a single file.
    
    Args:
        request: File path and sync option
        indexer: Code indexer instance
    
    Returns:
        Indexing results
    """
    try:
        result = indexer.index_file(request.file_path, sync=request.sync)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/index/directory")
def index_directory(
    request: IndexDirectoryRequest,
    indexer: CodeIndexer = Depends(get_indexer)
):
    """
    Index all files in a directory.
    
    Args:
        request: Directory path and options
        indexer: Code indexer instance
    
    Returns:
        List of indexing results
    """
    try:
        results = indexer.index_directory(
            request.directory_path,
            extensions=request.extensions,
            sync=request.sync
        )
        return {
            "total_files": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search")
def search_code(
    request: SearchRequest,
    indexer: CodeIndexer = Depends(get_indexer)
):
    """
    Search for code snippets using semantic similarity.
    
    Args:
        request: Search query and options
        indexer: Code indexer instance
    
    Returns:
        List of similar code snippets
    """
    try:
        results = indexer.search(
            request.query,
            top_k=request.top_k,
            filters=request.filters
        )
        return {
            "query": request.query,
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/delete/file")
def delete_file(
    request: DeleteRequest,
    indexer: CodeIndexer = Depends(get_indexer)
):
    """
    Delete all indexed data for a file.
    
    Args:
        request: File path to delete
        indexer: Code indexer instance
    
    Returns:
        Deletion results
    """
    try:
        result = indexer.delete_file(request.file_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/delete/directory")
def delete_directory(
    request: Dict[str, str] = Body(...),
    indexer: CodeIndexer = Depends(get_indexer)
):
    """
    Delete all indexed files from a directory.
    
    Args:
        request: Directory path to delete
        indexer: Code indexer instance
    
    Returns:
        List of deletion results
    """
    try:
        directory_path = request.get('directory_path')
        if not directory_path:
            raise HTTPException(status_code=400, detail="directory_path is required")
        
        results = indexer.delete_directory(directory_path)
        return {
            "total_deleted": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync/file")
def sync_file(
    request: IndexFileRequest,
    indexer: CodeIndexer = Depends(get_indexer)
):
    """
    Sync a file (re-index if changed).
    
    Args:
        request: File path
        indexer: Code indexer instance
    
    Returns:
        Sync results
    """
    try:
        result = indexer.sync_file(request.file_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sync/directory")
def sync_directory(
    request: IndexDirectoryRequest,
    indexer: CodeIndexer = Depends(get_indexer)
):
    """
    Sync a directory (re-index changed files).
    
    Args:
        request: Directory path and options
        indexer: Code indexer instance
    
    Returns:
        List of sync results
    """
    try:
        results = indexer.sync_directory(request.directory_path)
        return {
            "total_files": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/files")
def get_indexed_files(indexer: CodeIndexer = Depends(get_indexer)):
    """
    Get list of all indexed files.
    
    Returns:
        List of file paths
    """
    files = indexer.get_indexed_files()
    return {
        "total_files": len(files),
        "files": files
    }


@router.post("/status/file")
def get_file_status(
    request: Dict[str, str] = Body(...),
    indexer: CodeIndexer = Depends(get_indexer)
):
    """
    Get indexing status of a file.
    
    Args:
        request: File path
    
    Returns:
        File status information
    """
    try:
        file_path = request.get('file_path')
        if not file_path:
            raise HTTPException(status_code=400, detail="file_path is required")
        
        status = indexer.get_file_status(file_path)
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/config")
def read_config(config: Configuration = Depends(get_config)):
    """Get configuration (without sensitive data)"""
    return {
        "qdrant_url": config.QDRANT_URL,
        "neo4j_uri": config.NEO4J_URI,
        "embedding_model": config.EMBEDDING_MODEL,
        "collection_name": config.COLLECTION_NAME
    }

