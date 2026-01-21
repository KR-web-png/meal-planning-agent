"""Vector store implementation using ChromaDB."""

import chromadb
from typing import List, Dict, Any, Optional
import hashlib
from pathlib import Path

from config import settings as app_settings


class VectorStore:
    """ChromaDB-based vector store for document embeddings.
    
    Manages storage and retrieval of embedded documents for RAG.
    """
    
    def __init__(
        self,
        collection_name: str = "meal_planning_knowledge",
        persist_directory: Optional[str] = None
    ):
        """Initialize the vector store.
        
        Args:
            collection_name: Name of the ChromaDB collection
            persist_directory: Directory to persist database
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory or app_settings.chroma_persist_directory
        
        # Ensure directory exists
        Path(self.persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client with telemetry disabled
        self.client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=chromadb.Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
        except Exception:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Nutrition and meal planning knowledge base"}
            )
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> None:
        """Add documents to the vector store.
        
        Args:
            documents: List of document texts
            metadatas: Optional metadata for each document
            ids: Optional custom IDs (auto-generated if not provided)
        """
        if not documents:
            return
        
        # Generate IDs if not provided
        if ids is None:
            ids = [self._generate_id(doc) for doc in documents]
        
        # Add default metadata if not provided
        if metadatas is None:
            metadatas = [{} for _ in documents]
        
        # Add to collection
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
    
    def query(
        self,
        query_text: str,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Query the vector store for similar documents.
        
        Args:
            query_text: Query string
            n_results: Number of results to return
            where: Optional metadata filter
            
        Returns:
            Query results with documents, metadatas, and distances
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where
        )
        
        return results
    
    def get_similar_documents(
        self,
        query_text: str,
        n_results: int = 5
    ) -> List[Dict[str, Any]]:
        """Get similar documents with simplified return format.
        
        Args:
            query_text: Query string
            n_results: Number of results to return
            
        Returns:
            List of documents with content, metadata, and score
        """
        results = self.query(query_text, n_results)
        
        documents = []
        for i in range(len(results["documents"][0])):
            documents.append({
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "score": 1.0 - results["distances"][0][i]  # Convert distance to similarity
            })
        
        return documents
    
    def delete_collection(self) -> None:
        """Delete the entire collection."""
        self.client.delete_collection(name=self.collection_name)
    
    def count_documents(self) -> int:
        """Get count of documents in collection.
        
        Returns:
            Number of documents
        """
        return self.collection.count()
    
    def _generate_id(self, document: str) -> str:
        """Generate unique ID for a document.
        
        Args:
            document: Document text
            
        Returns:
            Unique document ID
        """
        return hashlib.md5(document.encode()).hexdigest()
    
    def persist(self) -> None:
        """Persist the database to disk."""
        # ChromaDB PersistentClient auto-persists
        # This method exists for API compatibility
        pass
