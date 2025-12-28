"""Memory Agent - Stores and retrieves conversation memory"""

from typing import Dict, Any, List, Optional
from vector_memory import VectorMemory


class MemoryAgent:
    """Stores and retrieves conversation memory"""
    
    def __init__(self):
        self.vector_memory = VectorMemory()
        self.session_memory = {}  # Short-term memory for current session
    
    def store(self, user_id: str, conversation: str, metadata: Optional[Dict] = None) -> str:
        """Store conversation in memory"""
        conv_id = self.vector_memory.add_memory(
            user_id=user_id,
            conversation_summary=conversation,
            metadata=metadata
        )
        return conv_id
    
    def retrieve(self, user_id: str, query: str, n_results: int = 3) -> List[Dict]:
        """Retrieve relevant past conversations"""
        memories = self.vector_memory.retrieve_memory(
            query=query,
            user_id=user_id,
            n_results=n_results
        )
        return memories
    
    def update_session(self, session_id: str, key: str, value: Any):
        """Update short-term session memory"""
        if session_id not in self.session_memory:
            self.session_memory[session_id] = {}
        self.session_memory[session_id][key] = value
    
    def get_session(self, session_id: str) -> Dict:
        """Get session memory"""
        return self.session_memory.get(session_id, {})
