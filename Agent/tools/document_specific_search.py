"""Document-specific search tool for @beacon in document chat"""
import logging
from typing import Optional

from Agent.embeddings.bge_embedder import BGEEmbedder
from Agent.vector_store.pgvector_store import PGVectorStore

logger = logging.getLogger(__name__)

_embedder: Optional[BGEEmbedder] = None
_vector_store: Optional[PGVectorStore] = None


def _get_components():
    global _embedder, _vector_store
    if _embedder is None:
        _embedder = BGEEmbedder()
    if _vector_store is None:
        _vector_store = PGVectorStore()
    return _embedder, _vector_store


def search_within_document(
    document_id: int,
    query: str,
    user_role: str = None,
    user_institution_id: int = None,
    top_k: int = 5
) -> str:
    """Search ONLY within a specific document for @beacon invocations"""
    try:
        logger.info(f"Searching within document {document_id} for query: {query}")
        embedder, vector_store = _get_components()
        
        query_embedding = embedder.embed_query(query)
        
        results = vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            user_role=user_role,
            user_institution_id=user_institution_id,
            document_id_filter=document_id
        )
        
        if not results:
            return f"No relevant information found in this document for query: '{query}'"
        
        formatted_results = []
        formatted_results.append(f"Found {len(results)} relevant sections in the document:\n")
        
        for i, result in enumerate(results, 1):
            chunk_text = result.get("text") or result.get("chunk_text", "")
            score = result.get("score", 0.0)
            chunk_metadata = result.get("metadata") or result.get("chunk_metadata", {})
            page_number = chunk_metadata.get("page_number", "Unknown")
            
            formatted_results.append(f"\n--- Result {i} (Relevance: {score:.2f}) ---")
            formatted_results.append(f"Page: {page_number}")
            formatted_results.append(f"Content: {chunk_text[:500]}...")
            formatted_results.append("")
        
        return "\n".join(formatted_results)
        
    except Exception as e:
        logger.error(f"Error searching within document {document_id}: {str(e)}")
        return f"Error searching document: {str(e)}"
