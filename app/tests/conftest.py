"""
Pytest configuration and shared fixtures
"""
import pytest
import os
import tempfile
import shutil
from pathlib import Path
from app.embedding.python_parser import PythonParser
from app.embedding.code_indexer import CodeIndexer
from app.config.config import get_settings


@pytest.fixture(scope="session")
def config():
    """Create a test configuration"""
    cfg = get_settings()
    
    # Override with environment variables if available
    cfg.QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
    cfg.NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    cfg.NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
    cfg.NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password")
    cfg.EMBEDDING_MODEL = "jina-code-embeddings-05b"
    cfg.COLLECTION_NAME = "code_embeddings_test"
    
    return cfg


@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests"""
    test_dir = tempfile.mkdtemp()
    yield test_dir
    shutil.rmtree(test_dir)


@pytest.fixture
def sample_code():
    """Sample Python code for testing"""
    return '''
"""
Test module for code embedding
"""
from typing import List, Dict


class Calculator:
    """Simple calculator class"""
    
    def __init__(self):
        self.value = 0
    
    def add(self, x: float) -> float:
        """Add a number to the current value"""
        self.value += x
        return self.value
    
    def subtract(self, x: float) -> float:
        """Subtract a number from the current value"""
        self.value -= x
        return self.value


def fibonacci(n: int) -> List[int]:
    """
    Generate Fibonacci sequence
    
    Args:
        n: Number of elements
    
    Returns:
        List of Fibonacci numbers
    """
    if n <= 0:
        return []
    if n == 1:
        return [0]
    if n == 2:
        return [0, 1]
    
    result = [0, 1]
    for i in range(2, n):
        result.append(result[i-1] + result[i-2])
    return result


async def async_operation():
    """Async function example"""
    import asyncio
    await asyncio.sleep(0.1)
    return "done"
'''


@pytest.fixture
def test_file(temp_dir, sample_code):
    """Create a test Python file"""
    test_file = os.path.join(temp_dir, "test_module.py")
    with open(test_file, 'w') as f:
        f.write(sample_code)
    return test_file


@pytest.fixture
def code_parser():
    """Create a code parser instance"""
    return PythonParser()


@pytest.fixture
def indexer():
    """Create a code indexer instance for integration tests"""
    indexer = CodeIndexer()
    yield indexer
    indexer.close()

