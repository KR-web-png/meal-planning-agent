"""RAG retriever - retrieves relevant context from vector store."""

from typing import List, Optional, Dict, Any

from agent.rag.vector_store import VectorStore
from agent.schemas import RetrievedDocument
from config import settings


class RAGRetriever:
    """Retrieves relevant documents from vector store for RAG.
    
    Provides semantic search capabilities to ground LLM responses
    in actual nutrition knowledge.
    """
    
    def __init__(self, vector_store: Optional[VectorStore] = None):
        """Initialize the RAG retriever.
        
        Args:
            vector_store: Optional vector store instance (created if not provided)
        """
        self.vector_store = vector_store or VectorStore()
        self.top_k = settings.retrieval_top_k
    
    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[RetrievedDocument]:
        """Retrieve relevant documents for a query.
        
        Args:
            query: Search query
            top_k: Number of documents to retrieve (defaults to config)
            filter_metadata: Optional metadata filter
            
        Returns:
            List of retrieved documents with scores
        """
        k = top_k or self.top_k
        
        # Get similar documents
        results = self.vector_store.get_similar_documents(
            query_text=query,
            n_results=k
        )
        
        # Convert to RetrievedDocument schema
        documents = []
        for result in results:
            documents.append(RetrievedDocument(
                content=result["content"],
                metadata=result["metadata"],
                score=result["score"]
            ))
        
        return documents
    
    def retrieve_as_context(
        self,
        query: str,
        top_k: Optional[int] = None
    ) -> List[str]:
        """Retrieve documents formatted as context strings.
        
        Args:
            query: Search query
            top_k: Number of documents to retrieve
            
        Returns:
            List of document content strings
        """
        documents = self.retrieve(query, top_k)
        return [doc.content for doc in documents]
    
    def retrieve_with_scores(
        self,
        query: str,
        top_k: Optional[int] = None,
        score_threshold: float = 0.5
    ) -> List[RetrievedDocument]:
        """Retrieve documents filtering by minimum score.
        
        Args:
            query: Search query
            top_k: Number of documents to retrieve
            score_threshold: Minimum similarity score (0-1)
            
        Returns:
            List of documents above score threshold
        """
        documents = self.retrieve(query, top_k)
        return [doc for doc in documents if doc.score >= score_threshold]
    
    def is_ready(self) -> bool:
        """Check if retriever has documents available.
        
        Returns:
            True if vector store has documents, False otherwise
        """
        return self.vector_store.count_documents() > 0
    
    def get_document_count(self) -> int:
        """Get total number of documents in vector store.
        
        Returns:
            Document count
        """
        return self.vector_store.count_documents()
