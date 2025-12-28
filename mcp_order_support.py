"""
MCP Server for Order Support Agent
Run: python mcp_order_support.py
"""

from mcp.server import Server
from mcp.types import Tool, TextContent
from order_support_agent import OrderSupportAgent
import json
import asyncio

# Initialize agent
order_agent = OrderSupportAgent()
app = Server("order-support")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools"""
    return [
        Tool(
            name="check_order_status",
            description="Check order status, tracking number, and delivery ETA by order ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order ID (e.g., ORD12345)"
                    }
                },
                "required": ["order_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Execute tool calls"""
    
    if name == "check_order_status":
        order_id = arguments.get("order_id", "")
        result = order_agent.check_order(order_id)
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    return [TextContent(
        type="text",
        text=json.dumps({"error": f"Unknown tool: {name}"})
    )]


async def main():
    """Run MCP server"""
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
