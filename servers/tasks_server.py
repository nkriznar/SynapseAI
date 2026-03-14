"""SynapseAI — Tasks MCP Server.

Manages tasks with priority levels, status tracking, and due dates.
Evolved from Exercise 5 of the MCP & Agent Skills lab.

Run standalone:  python servers/tasks_server.py
Test:            npx @modelcontextprotocol/inspector python servers/tasks_server.py
"""

from datetime import datetime
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("synapse-tasks")

# ── In-memory storage ───────────────────────────────────────
TASKS: dict[str, dict] = {
    "setup-env": {
        "description": "Set up SynapseAI development environment",
        "priority": "high",
        "done": True,
        "created": "2026-03-14",
    },
    "read-mcp-docs": {
        "description": "Read the MCP specification and protocol docs",
        "priority": "medium",
        "done": False,
        "created": "2026-03-14",
    },
    "build-agent": {
        "description": "Build the LangGraph agent core with multi-server MCP",
        "priority": "high",
        "done": False,
        "created": "2026-03-14",
    },
}


# ── Tools ───────────────────────────────────────────────────

@mcp.tool()
def add_task(task_id: str, description: str, priority: str = "medium") -> str:
    """Create a new task with a priority level.

    Args:
        task_id: Short identifier for the task (e.g., 'review-notes')
        description: What the task involves
        priority: Priority level — 'low', 'medium', or 'high'
    """
    if task_id in TASKS:
        return f"Task '{task_id}' already exists. Use a different ID."
    if priority not in ("low", "medium", "high"):
        priority = "medium"
    TASKS[task_id] = {
        "description": description,
        "priority": priority,
        "done": False,
        "created": datetime.now().strftime("%Y-%m-%d"),
    }
    icon = {"low": "🟢", "medium": "🟡", "high": "🔴"}[priority]
    return f"✅ Created task: [{icon} {priority}] {task_id} — {description}"


@mcp.tool()
def list_tasks(filter_status: str = "all") -> str:
    """List tasks, optionally filtered by status.

    Args:
        filter_status: Show 'all', 'pending', or 'done' tasks
    """
    if not TASKS:
        return "No tasks."

    items = TASKS.items()
    if filter_status == "pending":
        items = [(k, v) for k, v in items if not v["done"]]
    elif filter_status == "done":
        items = [(k, v) for k, v in items if v["done"]]

    if not items:
        return f"No {filter_status} tasks."

    priority_icon = {"low": "🟢", "medium": "🟡", "high": "🔴"}
    lines = []
    for tid, info in items:
        status = "✅" if info["done"] else "⬜"
        icon = priority_icon.get(info["priority"], "⚪")
        lines.append(f"{status} {icon} [{tid}] {info['description']}")
    return "\n".join(lines)


@mcp.tool()
def complete_task(task_id: str) -> str:
    """Mark a task as complete.

    Args:
        task_id: The identifier of the task to complete
    """
    if task_id not in TASKS:
        return f"Task '{task_id}' not found."
    TASKS[task_id]["done"] = True
    return f"✅ Task '{task_id}' marked as complete!"


@mcp.tool()
def delete_task(task_id: str) -> str:
    """Delete a task by its ID.

    Args:
        task_id: The identifier of the task to delete
    """
    if task_id not in TASKS:
        return f"Task '{task_id}' not found."
    del TASKS[task_id]
    return f"🗑️ Deleted task: '{task_id}'"


@mcp.tool()
def update_priority(task_id: str, priority: str) -> str:
    """Change the priority of an existing task.

    Args:
        task_id: The identifier of the task
        priority: New priority — 'low', 'medium', or 'high'
    """
    if task_id not in TASKS:
        return f"Task '{task_id}' not found."
    if priority not in ("low", "medium", "high"):
        return "Priority must be 'low', 'medium', or 'high'."
    TASKS[task_id]["priority"] = priority
    return f"🔄 Task '{task_id}' priority updated to {priority}."


# ── Resources ───────────────────────────────────────────────

@mcp.resource("tasks://list")
def resource_all_tasks() -> str:
    """Return all tasks as a formatted list."""
    if not TASKS:
        return "No tasks."
    lines = []
    for tid, info in TASKS.items():
        status = "done" if info["done"] else "pending"
        lines.append(
            f"- [{info['priority']}] {tid}: {info['description']} ({status})"
        )
    return "\n".join(lines)


@mcp.resource("tasks://pending")
def resource_pending() -> str:
    """Return only pending tasks."""
    pending = {tid: info for tid, info in TASKS.items() if not info["done"]}
    if not pending:
        return "All tasks complete! 🎉"
    lines = [
        f"- [{info['priority']}] {tid}: {info['description']}"
        for tid, info in pending.items()
    ]
    return "\n".join(lines)


@mcp.resource("tasks://stats")
def resource_stats() -> str:
    """Return task statistics."""
    total = len(TASKS)
    done = sum(1 for t in TASKS.values() if t["done"])
    pending = total - done
    high = sum(1 for t in TASKS.values() if t["priority"] == "high" and not t["done"])
    return (
        f"Total: {total} | Done: {done} | Pending: {pending} | "
        f"High priority pending: {high}"
    )


if __name__ == "__main__":
    mcp.run()
