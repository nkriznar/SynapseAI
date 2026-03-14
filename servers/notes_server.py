"""SynapseAI — Notes MCP Server.

Manages notes with full CRUD, tagging, and search capabilities.
Evolved from Exercise 2 of the MCP & Agent Skills lab.

Run standalone:  python servers/notes_server.py
Test:            npx @modelcontextprotocol/inspector python servers/notes_server.py
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("synapse-notes")

# ── In-memory storage ───────────────────────────────────────
NOTES: dict[str, str] = {
    "welcome": "Welcome to SynapseAI! This is your intelligent notes system.",
    "mcp-overview": (
        "MCP (Model Context Protocol) is an open standard that lets AI models "
        "connect to external tools and data sources through a unified interface."
    ),
}

TAGS: dict[str, list[str]] = {
    "welcome": ["getting-started"],
    "mcp-overview": ["mcp", "ai", "architecture"],
}


# ── Tools ───────────────────────────────────────────────────

@mcp.tool()
def add_note(title: str, content: str) -> str:
    """Save a new note with a title and content.

    Args:
        title: Short identifier for the note (used as key, lowercase recommended)
        content: The full text content of the note
    """
    NOTES[title] = content
    return f"✅ Saved note: '{title}'"


@mcp.tool()
def search_notes(query: str) -> str:
    """Search notes by keyword across titles and content.

    Args:
        query: Search term to find in note titles or content
    """
    results = []
    for title, content in NOTES.items():
        if query.lower() in title.lower() or query.lower() in content.lower():
            snippet = content[:100] + "..." if len(content) > 100 else content
            tags = TAGS.get(title, [])
            tag_str = f" [{', '.join(tags)}]" if tags else ""
            results.append(f"📝 {title}{tag_str}: {snippet}")
    return "\n".join(results) if results else "No notes found matching your query."


@mcp.tool()
def delete_note(title: str) -> str:
    """Delete a note by its title.

    Args:
        title: The title of the note to delete
    """
    if title in NOTES:
        del NOTES[title]
        TAGS.pop(title, None)
        return f"🗑️ Deleted note: '{title}'"
    return f"Note not found: '{title}'"


@mcp.tool()
def tag_note(title: str, tags: str) -> str:
    """Add tags to an existing note for organization.

    Args:
        title: The title of the note to tag
        tags: Comma-separated list of tags (e.g., 'important,review,mcp')
    """
    if title not in NOTES:
        return f"Note not found: '{title}'"
    new_tags = [t.strip().lower() for t in tags.split(",") if t.strip()]
    if not new_tags:
        return "No valid tags provided."
    existing = TAGS.setdefault(title, [])
    added = [t for t in new_tags if t not in existing]
    existing.extend(added)
    return f"🏷️ Tags on '{title}': {existing}" if added else f"Tags already exist: {existing}"


@mcp.tool()
def search_by_tag(tag: str) -> str:
    """Find all notes that have a specific tag.

    Args:
        tag: The tag to search for (case-insensitive)
    """
    tag_lower = tag.strip().lower()
    results = []
    for title, tag_list in TAGS.items():
        if tag_lower in tag_list:
            snippet = NOTES.get(title, "")[:80]
            results.append(f"📝 {title} [{', '.join(tag_list)}]: {snippet}")
    return "\n".join(results) if results else f"No notes with tag '{tag}'."


# ── Resources ───────────────────────────────────────────────

@mcp.resource("notes://list")
def list_notes() -> str:
    """Return a formatted list of all note titles and their tags."""
    if not NOTES:
        return "No notes stored."
    lines = []
    for title in sorted(NOTES):
        tags = TAGS.get(title, [])
        tag_str = f" [{', '.join(tags)}]" if tags else ""
        lines.append(f"- {title}{tag_str}")
    return "\n".join(lines)


@mcp.resource("notes://note/{title}")
def get_note(title: str) -> str:
    """Return the content of a specific note."""
    return NOTES.get(title, f"Note not found: {title}")


@mcp.resource("notes://tags")
def list_all_tags() -> str:
    """Return a list of all unique tags across all notes."""
    all_tags: set[str] = set()
    for tag_list in TAGS.values():
        all_tags.update(tag_list)
    return "\n".join(f"- {tag}" for tag in sorted(all_tags)) if all_tags else "No tags yet."


# ── Prompts ─────────────────────────────────────────────────

@mcp.prompt()
def summarize_notes(style: str = "brief") -> str:
    """Create a prompt to summarize all stored notes."""
    notes_text = "\n\n".join(
        f"## {title}\n{content}" for title, content in NOTES.items()
    )
    return f"Summarize the following notes in a {style} format:\n\n{notes_text}"


if __name__ == "__main__":
    mcp.run()
