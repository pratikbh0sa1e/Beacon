from typing import List, Dict
from .base_chunker import BaseChunker

class FixedChunker(BaseChunker):
    """Fixed-size chunking strategy"""
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than 0")
        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("overlap must be >= 0 and strictly less than chunk_size")
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """Chunk text into fixed-size pieces"""
        if not text or not text.strip():
            return []
        
        chunks = []
        start = 0
        chunk_index = 0
        text_length = len(text)
        
        while start < text_length:
            end = min(start + self.chunk_size, text_length)
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunk_metadata = metadata.copy() if metadata else {}
                chunk_metadata["chunk_index"] = chunk_index
                chunks.append({
                    "text": chunk_text,
                    "metadata": chunk_metadata
                })
                chunk_index += 1
            
            if end >= text_length:
                break
            start = end - self.overlap
        
        return chunks
