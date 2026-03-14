"""SynapseAI — FastAPI Web Application.

Serves the dashboard UI and provides the /chat API endpoint
that connects to the LangGraph agent with multi-server MCP tools.

Run with:  python app.py
"""

import os
import uuid
import asyncio

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

load_dotenv()

app = FastAPI(title="SynapseAI", version="1.0.0")

# Serve static files
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Global agent state
_agent = None
_client = None


@app.on_event("startup")
async def startup():
    """Initialize MCP connections and create the agent on startup."""
    global _agent, _client
    from agent.graph import create_agent_with_client
    _client, _agent = await create_agent_with_client()
    print("✅ SynapseAI agent connected to all MCP servers")


@app.on_event("shutdown")
async def shutdown():
    """Clean up MCP connections on shutdown."""
    global _client
    if _client:
        await _client.__aexit__(None, None, None)
        print("🔌 MCP connections closed")


@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    """Serve the dashboard HTML."""
    index_path = os.path.join(STATIC_DIR, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.post("/chat")
async def chat_endpoint(request: Request):
    """Process a chat message through the agent."""
    body = await request.json()
    message = body.get("message", "").strip()
    thread_id = body.get("thread_id", "default")

    if not message:
        return JSONResponse({"error": "Empty message"}, status_code=400)

    if _agent is None:
        return JSONResponse(
            {"error": "Agent not initialized yet. Please wait..."},
            status_code=503,
        )

    try:
        from agent.graph import chat
        response = await chat(_agent, message, thread_id)
        return JSONResponse({"response": response, "thread_id": thread_id})
    except Exception as e:
        error_msg = str(e)
        # Provide a friendlier message for rate limits
        if "RESOURCE_EXHAUSTED" in error_msg or "429" in error_msg:
            return JSONResponse({
                "response": (
                    "⚠️ Rate limit reached on the AI provider. "
                    "The free tier allows 5 requests/minute. "
                    "Please wait a moment and try again."
                ),
                "thread_id": thread_id,
            })
        return JSONResponse({"error": error_msg}, status_code=500)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "agent_ready": _agent is not None,
        "services": ["notes", "tasks", "shop", "weather"],
    }


if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
