import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from datetime import datetime
from typing import List, Dict, Any, Optional
import hashlib

class VectorMemory:
    """Manages conversation memory using ChromaDB"""

    def __init__(self, collection_name: str = "customer_memory", persist_directory: str = "./chroma_db"):
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))

        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            ),
            metadata={"description": "Customer conversation memory"}
        )

    def add_memory(
        self,
        user_id: str,
        conversation_summary: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        timestamp = datetime.now().isoformat()
        conversation_id = hashlib.md5(f"{user_id}_{timestamp}".encode()).hexdigest()[:16]

        memory_metadata = {"user_id": user_id, "timestamp": timestamp, **(metadata or {})}

        self.collection.add(
            documents=[conversation_summary],
            metadatas=[memory_metadata],
            ids=[conversation_id]
        )
        return conversation_id

    def retrieve_memory(
        self,
        query: str,
        user_id: Optional[str] = None,
        n_results: int = 5
    ) -> List[Dict[str, Any]]:
        where_filter = {"user_id": user_id} if user_id else None

        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter
        )

        memories = []
        if results['documents'] and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                memories.append({
                    "id": results['ids'][0][i],
                    "document": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i] if 'distances' in results else None
                })
        return memories

