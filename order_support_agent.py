"""Order Support Agent - Handles order status inquiries"""

from typing import Dict, Any


class OrderSupportAgent:
    """Handles order status inquiries"""
    
    def __init__(self):
        # Simulated order database
        self.orders = {
            "ORD12345": {"status": "shipped", "tracking": "TRK987654", "eta": "2025-12-30"},
            "ORD12346": {"status": "processing", "tracking": None, "eta": "2025-12-31"},
            "ORD12347": {"status": "delivered", "tracking": "TRK987655", "eta": "2025-12-27"}
        }
    
    def check_order(self, order_id: str) -> Dict[str, Any]:
        """Check order status"""
        order = self.orders.get(order_id.upper())
        
        if order:
            return {
                "order_id": order_id.upper(),
                "status": order["status"],
                "tracking": order["tracking"],
                "eta": order["eta"],
                "message": f"Your order is {order['status']}."
            }
        
        return {
            "order_id": order_id,
            "status": "not_found",
            "message": "Order not found. Please verify your order number."
        }
