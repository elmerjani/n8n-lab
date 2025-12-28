"""Escalation Agent - Decides when to escalate to human"""

from typing import Dict, Any
from datetime import datetime


class EscalationAgent:
    """Decides when to escalate to human"""
    
    def __init__(self):
        self.escalation_triggers = [
            "speak to human",
            "talk to manager",
            "this is urgent",
            "not satisfied",
            "complaint",
            "legal action"
        ]
        self.escalation_threshold = 2  # Number of failed attempts before escalation
        self.confidence_threshold = 0.5  # Confidence below this triggers escalation
        self.policy_constraints = {
            "max_refund_amount": 1000,
            "max_order_age_days": 30,
            "max_response_time_minutes": 10
        }
    
    def should_escalate(
        self, 
        message: str, 
        failed_attempts: int = 0, 
        sentiment: str = "neutral",
        confidence: float = 1.0,
        policy_exceeded: bool = False
    ) -> Dict[str, Any]:
        """Determine if conversation should be escalated
        
        Escalation occurs when:
        - Confidence is low
        - User sentiment is negative
        - Policy constraints are exceeded
        """
        message_lower = message.lower()
        
        # Check explicit escalation requests
        explicit_request = any(trigger in message_lower for trigger in self.escalation_triggers)
        
        # Check failed attempts threshold
        too_many_failures = failed_attempts >= self.escalation_threshold
        
        # Check negative sentiment
        negative_sentiment = sentiment == "negative"
        
        # Check low confidence
        low_confidence = confidence < self.confidence_threshold
        
        # Check policy constraints
        policy_violated = policy_exceeded
        
        should_escalate = (
            explicit_request or 
            too_many_failures or 
            negative_sentiment or 
            low_confidence or 
            policy_violated
        )
        
        return {
            "escalate": should_escalate,
            "reason": self._get_escalation_reason(
                explicit_request, 
                too_many_failures, 
                negative_sentiment,
                low_confidence,
                policy_violated
            ),
            "priority": self._get_priority(
                explicit_request, 
                too_many_failures, 
                negative_sentiment,
                low_confidence,
                policy_violated
            ),
            "confidence": confidence,
            "sentiment": sentiment
        }
    
    def _get_escalation_reason(
        self, 
        explicit: bool, 
        failures: bool, 
        negative: bool,
        low_confidence: bool,
        policy_violated: bool
    ) -> str:
        """Get reason for escalation"""
        if explicit:
            return "Customer requested human agent"
        elif failures:
            return "Multiple failed resolution attempts"
        elif negative:
            return "Negative customer sentiment detected"
        elif low_confidence:
            return "Low confidence in automated response"
        elif policy_violated:
            return "Policy constraints exceeded"
        return "Unknown"
    
    def _get_priority(
        self, 
        explicit: bool, 
        failures: bool, 
        negative: bool,
        low_confidence: bool,
        policy_violated: bool
    ) -> str:
        """Determine escalation priority"""
        if explicit and negative:
            return "high"
        elif policy_violated or (negative and low_confidence):
            return "high"
        elif failures or negative or low_confidence:
            return "medium"
        return "low"
    
    def check_policy_constraints(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check if request exceeds policy constraints"""
        violations = []
        
        refund_amount = request_data.get("refund_amount", 0)
        if refund_amount > self.policy_constraints["max_refund_amount"]:
            violations.append(f"Refund amount ${refund_amount} exceeds limit of ${self.policy_constraints['max_refund_amount']}")
        
        order_age_days = request_data.get("order_age_days", 0)
        if order_age_days > self.policy_constraints["max_order_age_days"]:
            violations.append(f"Order age {order_age_days} days exceeds {self.policy_constraints['max_order_age_days']} day policy")
        
        return {
            "exceeded": len(violations) > 0,
            "violations": violations
        }
    
    def create_ticket(self, user_id: str, conversation_summary: str, priority: str) -> Dict[str, Any]:
        """Create escalation ticket"""
        ticket_id = f"TICKET{datetime.now().strftime('%Y%m%d%H%M%S')}"
        return {
            "ticket_id": ticket_id,
            "user_id": user_id,
            "priority": priority,
            "status": "open",
            "summary": conversation_summary,
            "created_at": datetime.now().isoformat(),
            "message": f"Your request has been escalated. Ticket ID: {ticket_id}. A human agent will contact you shortly."
        }
