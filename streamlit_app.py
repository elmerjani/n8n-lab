"""
Streamlit GUI for Multi-Agent Customer Support System
Run: streamlit run streamlit_app.py
"""

import streamlit as st
import requests

# Configuration
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="AI Customer Support",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 AI Customer Support")
st.markdown("---")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "user_id" not in st.session_state:
    st.session_state.user_id = "user_001"
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# Sidebar
with st.sidebar:
    st.header("Settings")
    st.session_state.user_id = st.text_input("User ID", value=st.session_state.user_id)
    
    st.markdown("---")
    st.header("Quick Actions")
    
    if st.button("Check Order Status"):
        order_id = st.text_input("Order ID", value="ORD12345", key="order_input")
        if order_id:
            st.session_state.messages.append({"role": "user", "content": f"Check order {order_id}"})
    
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.session_id = None
        st.rerun()
    
    st.markdown("---")
    st.markdown("**Available Intents:**")
    st.markdown("- Order Status")
    st.markdown("- Refund Request")
    st.markdown("- FAQ / Policy")
    st.markdown("- Escalation")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "agent" in message:
            st.caption(f"Agent: {message['agent']}")

# Chat input
if prompt := st.chat_input("How can we help you today?"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Call API
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "user_id": st.session_state.user_id,
                        "message": prompt,
                        "session_id": st.session_state.session_id
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Update session ID
                    st.session_state.session_id = data.get("session_id")
                    
                    # Display response
                    reply = data.get("response", "Sorry, I couldn't process that.")
                    agent = data.get("agent", "unknown")
                    
                    st.markdown(reply)
                    st.caption(f"Agent: {agent}")
                    
                    # Check if escalated
                    if data.get("escalated"):
                        st.warning("⚠️ Your request has been escalated to a human agent.")
                        if "ticket" in data:
                            st.info(f"Ticket ID: {data['ticket']['ticket_id']}")
                    
                    # Store response
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": reply,
                        "agent": agent
                    })
                else:
                    st.error(f"Error: {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to API. Make sure the server is running on port 8000.")
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Footer
st.markdown("---")
st.caption("Multi-Agent Customer Support System | Powered by Ollama & n8n")
