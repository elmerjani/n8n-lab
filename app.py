from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from vector_memory import VectorMemory
from coordinator_agent import CoordinatorAgent
from order_support_agent import OrderSupportAgent
from knowledge_agent import KnowledgeAgent
from refund_agent import RefundAgent
from escalation_agent import EscalationAgent
import uuid

# Initialize FastAPI and agents
app = FastAPI(title="Multi-Agent Customer Support API")
memory_manager = VectorMemory()
coordinator = CoordinatorAgent()

# Initialize individual agents for direct access
order_agent = OrderSupportAgent()
knowledge_agent = KnowledgeAgent()
refund_agent = RefundAgent()
escalation_agent = EscalationAgent()

# Request models
class ChatRequest(BaseModel):
    user_id: str
    message: str
    session_id: Optional[str] = None

class MemorySaveRequest(BaseModel):
    user_id: str
    conversation_summary: str
    metadata: Optional[Dict[str, Any]] = None

class MemoryQueryRequest(BaseModel):
    query: str
    user_id: Optional[str] = None
    n_results: int = 5

# Main chat endpoint
@app.post("/chat")
def chat(req: ChatRequest):
    """Main endpoint to interact with the multi-agent system"""
    session_id = req.session_id or str(uuid.uuid4())
    
    response = coordinator.process_message(
        user_id=req.user_id,
        message=req.message,
        session_id=session_id
    )
    
    return {
        "session_id": session_id,
        "user_id": req.user_id,
        "message": req.message,
        **response
    }

# Get conversation history
@app.get("/history/{user_id}")
def get_history(user_id: str, query: str = ""):
    """Retrieve conversation history for a user"""
    history = coordinator.get_conversation_history(user_id, query)
    return {"user_id": user_id, "history": history}

# Memory endpoints (legacy support)
@app.post("/memory/save")
def save_memory(req: MemorySaveRequest):
    conversation_id = memory_manager.add_memory(
        user_id=req.user_id,
        conversation_summary=req.conversation_summary,
        metadata=req.metadata
    )
    return {"status": "success", "conversation_id": conversation_id}

@app.post("/memory/query")
def query_memory(req: MemoryQueryRequest):
    results = memory_manager.retrieve_memory(
        query=req.query,
        user_id=req.user_id,
        n_results=req.n_results
    )
    return {"results": results}

# MCP-compatible endpoints for n8n
class OrderStatusRequest(BaseModel):
    order_id: str

class FAQRequest(BaseModel):
    query: str

class RefundRequest(BaseModel):
    order_id: str
    reason: str

class EscalationCheckRequest(BaseModel):
    message: str
    failed_attempts: int = 0
    sentiment: str = "neutral"
    confidence: float = 1.0
    policy_exceeded: bool = False

@app.post("/mcp/check_order_status")
def mcp_check_order_status(req: OrderStatusRequest):
    """MCP-compatible: Check order status"""
    result = order_agent.check_order(req.order_id)
    return result

@app.post("/mcp/answer_faq")
def mcp_answer_faq(req: FAQRequest):
    """MCP-compatible: Answer FAQ"""
    result = knowledge_agent.answer(req.query)
    return result

@app.post("/mcp/process_refund")
def mcp_process_refund(req: RefundRequest):
    """MCP-compatible: Process refund"""
    result = refund_agent.process_refund(req.order_id, req.reason)
    return result

@app.post("/mcp/check_escalation")
def mcp_check_escalation(req: EscalationCheckRequest):
    """MCP-compatible: Check if escalation needed"""
    result = escalation_agent.should_escalate(
        message=req.message,
        failed_attempts=req.failed_attempts,
        sentiment=req.sentiment,
        confidence=req.confidence,
        policy_exceeded=req.policy_exceeded
    )
    return result

# Health check
@app.get("/")
def root():
    return {
        "service": "Multi-Agent Customer Support System",
        "agents": [
            "Coordinator",
            "Intent Classifier",
            "Knowledge Agent",
            "Order Support Agent",
            "Refund Agent",
            "Memory Agent",
            "Escalation Agent"
        ],
        "mcp_endpoints": [
            "/mcp/check_order_status",
            "/mcp/answer_faq",
            "/mcp/process_refund",
            "/mcp/check_escalation"
        ],
        "status": "operational"
    }
