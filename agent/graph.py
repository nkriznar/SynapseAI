"""SynapseAI — LangGraph Agent Core.

Builds a ReAct agent with MCP tools, stateful memory, and multi-turn
conversation support. This is the brain of SynapseAI.
"""

import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

from agent.prompts import SYSTEM_PROMPT
from agent.tools import get_mcp_config

load_dotenv()

MODEL = os.getenv("MODEL", "google_genai:gemini-2.5-flash")

# Shared checkpointer for multi-turn conversations
memory = MemorySaver()


async def create_agent_with_client():
    """Create an MCP client and ReAct agent. Returns (client, agent).

    The caller is responsible for using the client as an async context manager.
    """
    client = MultiServerMCPClient(get_mcp_config())
    await client.__aenter__()

    tools = client.get_tools()
    llm = init_chat_model(MODEL)

    agent = create_react_agent(
        llm,
        tools,
        checkpointer=memory,
        prompt=SYSTEM_PROMPT,
    )
    return client, agent


async def chat(agent, message: str, thread_id: str = "default") -> str:
    """Send a message to the agent and return its text response."""
    config = {"configurable": {"thread_id": thread_id}}

    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": message}]},
        config,
    )

    # Extract the last AI message content
    last = result["messages"][-1]
    if hasattr(last, "content"):
        if isinstance(last.content, str):
            return last.content
        # Handle structured content (list of dicts with 'text' keys)
        if isinstance(last.content, list):
            parts = [
                c["text"] for c in last.content
                if isinstance(c, dict) and "text" in c
            ]
            return "\n".join(parts) if parts else str(last.content)
    return str(last)
