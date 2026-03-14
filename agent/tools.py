"""SynapseAI — MCP Tool Loader.

Connects to all four MCP servers via MultiServerMCPClient and provides
the tools to the LangGraph agent.
"""

import os
import sys

from langchain_mcp_adapters.client import MultiServerMCPClient

# Resolve absolute path to the servers directory
_SERVERS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "servers")


def get_mcp_config() -> dict:
    """Return the MultiServerMCPClient configuration for all services."""
    python_exe = sys.executable
    return {
        "notes": {
            "command": python_exe,
            "args": [os.path.join(_SERVERS_DIR, "notes_server.py")],
            "transport": "stdio",
        },
        "tasks": {
            "command": python_exe,
            "args": [os.path.join(_SERVERS_DIR, "tasks_server.py")],
            "transport": "stdio",
        },
        "shop": {
            "command": python_exe,
            "args": [os.path.join(_SERVERS_DIR, "shop_server.py")],
            "transport": "stdio",
        },
        "weather": {
            "command": python_exe,
            "args": [os.path.join(_SERVERS_DIR, "weather_server.py")],
            "transport": "stdio",
        },
    }
