"""Intent Classifier Agent - Detects user intent from messages"""

class IntentClassifierAgent:
    """Detects user intent from messages"""
    
    def __init__(self):
        self.intents = {
            "order_status": ["order", "tracking", "shipment", "delivery", "where is my"],
            "refund": ["refund", "return", "money back", "cancel order", "reimbursement"],
            "faq": ["how to", "what is", "can i", "policy", "help", "question"],
            "escalation": ["speak to human", "manager", "representative", "urgent", "complaint"]
        }
    
    def classify(self, message: str) -> str:
        """Classify user intent based on keywords"""
        message_lower = message.lower()
        
        for intent, keywords in self.intents.items():
            if any(keyword in message_lower for keyword in keywords):
                return intent
        
        return "faq"  # Default to FAQ
