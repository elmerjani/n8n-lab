"""Knowledge Agent - Answers FAQ and policy questions"""

from typing import Dict, Any


class KnowledgeAgent:
    """Answers FAQ and policy questions"""
    
    def __init__(self):
        self.knowledge_base = {
            "shipping": "We offer free shipping on orders over $50. Standard delivery takes 3-5 business days.",
            "returns": "You can return items within 30 days of purchase for a full refund.",
            "payment": "We accept credit cards, PayPal, and Apple Pay.",
            "account": "You can create an account during checkout or on our website.",
            "support_hours": "Our support team is available Monday-Friday, 9 AM - 5 PM EST."
        }
    
    def answer(self, query: str) -> Dict[str, Any]:
        """Provide answer from knowledge base"""
        query_lower = query.lower()
        
        # Simple keyword matching
        for topic, answer in self.knowledge_base.items():
            if topic in query_lower:
                return {
                    "answer": answer,
                    "source": "knowledge_base",
                    "confidence": "high"
                }
        
        return {
            "answer": "I don't have specific information about that. Let me connect you with our support team.",
            "source": "fallback",
            "confidence": "low"
        }
