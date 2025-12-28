"""Coordinator Agent - Orchestrates the entire agent system"""

from typing import Dict, Any, List, Optional
import re
from intent_classifier_agent import IntentClassifierAgent
from knowledge_agent import KnowledgeAgent
from order_support_agent import OrderSupportAgent
from refund_agent import RefundAgent
from memory_agent import MemoryAgent
from escalation_agent import EscalationAgent


class CoordinatorAgent:
    """Orchestrates the entire agent system"""
    
    def __init__(self):
        self.intent_classifier = IntentClassifierAgent()
        self.knowledge_agent = KnowledgeAgent()
        self.order_agent = OrderSupportAgent()
        self.refund_agent = RefundAgent()
        self.memory_agent = MemoryAgent()
        self.escalation_agent = EscalationAgent()
        
        # Track conversation state
        self.conversation_state = {}
    
    def process_message(self, user_id: str, message: str, session_id: str) -> Dict[str, Any]:
        """Main orchestration logic"""
        
        # Get session state
        session = self.memory_agent.get_session(session_id)
        failed_attempts = session.get("failed_attempts", 0)
        
        # Analyze sentiment (simplified)
        sentiment = self._analyze_sentiment(message)
        
        # Check for escalation first (with preliminary confidence)
        escalation_check = self.escalation_agent.should_escalate(
            message=message,
            failed_attempts=failed_attempts,
            sentiment=sentiment,
            confidence=0.5  # Will be updated after agent response
        )
        
        if escalation_check["escalate"]:
            ticket = self.escalation_agent.create_ticket(
                user_id=user_id,
                conversation_summary=message,
                priority=escalation_check["priority"]
            )
            
            # Store in memory
            self.memory_agent.store(
                user_id=user_id,
                conversation=f"Escalated: {message}",
                metadata={"escalated": True, "ticket_id": ticket["ticket_id"]}
            )
            
            return {
                "response": ticket["message"],
                "agent": "escalation",
                "escalated": True,
                "ticket": ticket
            }
        
        # Classify intent
        intent = self.intent_classifier.classify(message)
        
        # Route to appropriate agent
        response = self._route_to_agent(intent, message, user_id, session_id)
        
        # Get confidence from response
        confidence = self._get_confidence_score(response)
        
        # Check if we should escalate based on response confidence
        if confidence < self.escalation_agent.confidence_threshold:
            escalation_check = self.escalation_agent.should_escalate(
                message=message,
                failed_attempts=failed_attempts,
                sentiment=sentiment,
                confidence=confidence
            )
            
            if escalation_check["escalate"]:
                ticket = self.escalation_agent.create_ticket(
                    user_id=user_id,
                    conversation_summary=message,
                    priority=escalation_check["priority"]
                )
                
                self.memory_agent.store(
                    user_id=user_id,
                    conversation=f"Escalated due to low confidence: {message}",
                    metadata={"escalated": True, "ticket_id": ticket["ticket_id"], "confidence": confidence}
                )
                
                return {
                    "response": ticket["message"],
                    "agent": "escalation",
                    "escalated": True,
                    "ticket": ticket,
                    "confidence": confidence
                }
        
        # Store conversation in memory
        self.memory_agent.store(
            user_id=user_id,
            conversation=f"User: {message}\nAgent: {response['response']}",
            metadata={"intent": intent, "agent": response["agent"], "confidence": confidence}
        )
        
        # Update session memory
        if response.get("success", True):
            self.memory_agent.update_session(session_id, "failed_attempts", 0)
        else:
            self.memory_agent.update_session(session_id, "failed_attempts", failed_attempts + 1)
        
        response["confidence"] = confidence
        response["sentiment"] = sentiment
        return response
    
    def _route_to_agent(self, intent: str, message: str, user_id: str, session_id: str) -> Dict[str, Any]:
        """Route message to appropriate agent based on intent"""
        
        if intent == "order_status":
            # Extract order ID from message (simplified)
            order_id = self._extract_order_id(message)
            if order_id:
                result = self.order_agent.check_order(order_id)
                return {
                    "response": result["message"],
                    "agent": "order_support",
                    "data": result,
                    "success": result["status"] != "not_found"
                }
            else:
                return {
                    "response": "Please provide your order number (e.g., ORD12345).",
                    "agent": "order_support",
                    "success": False
                }
        
        elif intent == "refund":
            # Extract order ID
            order_id = self._extract_order_id(message)
            if order_id:
                result = self.refund_agent.process_refund(order_id, message)
                return {
                    "response": result["message"],
                    "agent": "refund",
                    "data": result,
                    "success": True
                }
            else:
                return {
                    "response": "To process a refund, please provide your order number.",
                    "agent": "refund",
                    "success": False
                }
        
        elif intent == "faq":
            result = self.knowledge_agent.answer(message)
            return {
                "response": result["answer"],
                "agent": "knowledge",
                "confidence": result["confidence"],
                "success": result["confidence"] != "low"
            }
        
        else:
            # Default to knowledge agent
            result = self.knowledge_agent.answer(message)
            return {
                "response": result["answer"],
                "agent": "knowledge",
                "success": False
            }
    
    def _extract_order_id(self, message: str) -> Optional[str]:
        """Extract order ID from message (simplified pattern matching)"""
        # Look for pattern like ORD12345
        match = re.search(r'ORD\d+', message.upper())
        return match.group(0) if match else None
    
    def _analyze_sentiment(self, message: str) -> str:
        """Analyze sentiment from message (simplified keyword-based)"""
        negative_words = ["angry", "frustrated", "terrible", "awful", "hate", "disappointed", "worst", "horrible"]
        positive_words = ["thank", "great", "excellent", "happy", "satisfied", "appreciate"]
        
        message_lower = message.lower()
        
        negative_count = sum(1 for word in negative_words if word in message_lower)
        positive_count = sum(1 for word in positive_words if word in message_lower)
        
        if negative_count > positive_count:
            return "negative"
        elif positive_count > negative_count:
            return "positive"
        return "neutral"
    
    def _get_confidence_score(self, response: Dict[str, Any]) -> float:
        """Extract or calculate confidence score from agent response"""
        # If agent provides confidence
        if "confidence" in response:
            confidence_map = {"high": 0.9, "medium": 0.6, "low": 0.3}
            if isinstance(response["confidence"], str):
                return confidence_map.get(response["confidence"], 0.5)
            return response["confidence"]
        
        # Calculate based on success
        if response.get("success", True):
            return 0.8
        return 0.4
    
    def get_conversation_history(self, user_id: str, query: str = "") -> List[Dict]:
        """Retrieve conversation history for context"""
        return self.memory_agent.retrieve(user_id, query or "conversation history")
