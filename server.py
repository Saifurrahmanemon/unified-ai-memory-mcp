#!/usr/bin/env python3
"""
Unified AI Memory MCP Server
Persistent long-term memory for Claude, ChatGPT, Grok, Gemini and any MCP client.
Uses SQLite for storage. Run with stdio (default) or streamable-http.
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional
from fastmcp import FastMCP

# Database path (override with MEMORY_DB_PATH env var)
DB_PATH = os.getenv("MEMORY_DB_PATH", os.path.expanduser("~/.unified_ai_memory.db"))

mcp = FastMCP(
    "UnifiedAIMemory",
    instructions="""
This is a shared long-term memory store. Use it to remember facts, preferences,
decisions, and context that should be available across all AI assistants
(Claude, ChatGPT, Grok, Gemini, etc.).

Tools:
- remember: Store a new fact or update existing knowledge
- search: Find relevant memories by keyword or phrase
- list_memories: Show recent memories
- delete_memory: Remove a memory by ID
- update_memory: Edit an existing memory

Always call search or list_memories at the start of important conversations
to load relevant context. Save important new information with remember.
"""
)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                source TEXT
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_content ON memories(content)")
        conn.commit()

init_db()

@mcp.tool
def remember(content: str, tags: Optional[str] = None, source: Optional[str] = None) -> dict:
    """Store a durable fact, preference, decision, or piece of context.

    Args:
        content: The memory to store (keep it concise and factual)
        tags: Optional comma-separated tags (e.g. "preference,coding")
        source: Optional source identifier (e.g. "claude", "chatgpt")
    """
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO memories (content, tags, source) VALUES (?, ?, ?)",
            (content.strip(), tags, source)
        )
        memory_id = cursor.lastrowid
        conn.commit()
    return {"id": memory_id, "status": "stored", "content": content}

@mcp.tool
def search(query: str, limit: int = 10) -> list:
    """Search memories by keyword or phrase (simple text match)."""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT id, content, tags, created_at, source
               FROM memories
               WHERE content LIKE ? OR tags LIKE ?
               ORDER BY updated_at DESC
               LIMIT ?""",
            (f"%{query}%", f"%{query}%", limit)
        ).fetchall()
    return [dict(row) for row in rows]

@mcp.tool
def list_memories(limit: int = 20) -> list:
    """List the most recent memories."""
    with get_db() as conn:
        rows = conn.execute(
            """SELECT id, content, tags, created_at, updated_at, source
               FROM memories
               ORDER BY updated_at DESC
               LIMIT ?""",
            (limit,)
        ).fetchall()
    return [dict(row) for row in rows]

@mcp.tool
def update_memory(memory_id: int, content: str, tags: Optional[str] = None) -> dict:
    """Update an existing memory by ID."""
    with get_db() as conn:
        cursor = conn.execute(
            """UPDATE memories
               SET content = ?, tags = ?, updated_at = CURRENT_TIMESTAMP
               WHERE id = ?""",
            (content.strip(), tags, memory_id)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return {"error": "Memory not found"}
    return {"id": memory_id, "status": "updated"}

@mcp.tool
def delete_memory(memory_id: int) -> dict:
    """Delete a memory by ID."""
    with get_db() as conn:
        cursor = conn.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return {"error": "Memory not found"}
    return {"id": memory_id, "status": "deleted"}

if __name__ == "__main__":
    mcp.run()
