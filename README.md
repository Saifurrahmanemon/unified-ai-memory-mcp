# Unified AI Memory MCP Server

Open-source **Model Context Protocol (MCP)** server that gives Claude, ChatGPT, Grok, Gemini, Cursor, and any other MCP client a **shared long-term memory**.

Tell one AI something once — every other connected AI can recall it.

## Features

- `remember` — store facts, preferences, decisions
- `search` — keyword search across memories
- `list_memories` — recent memories
- `update_memory` / `delete_memory`
- SQLite persistence (file-based, no external services)
- Works over stdio (local) or can be adapted for HTTP

## Quick Start

```bash
git clone https://github.com/Saifurrahmanemon/unified-ai-memory-mcp.git
cd unified-ai-memory-mcp
pip install -r requirements.txt
python server.py
```

The database is created at `~/.unified_ai_memory.db` by default.
Override with the `MEMORY_DB_PATH` environment variable.

## Connect to your AIs

### Claude Desktop / Claude Code
Add to your Claude MCP config:

```json
{
  "mcpServers": {
    "unified-memory": {
      "command": "python",
      "args": ["/full/path/to/server.py"]
    }
  }
}
```

### ChatGPT (custom MCP / plugins)
Use the same stdio command or run with HTTP transport if supported.

### Grok / Gemini / Cursor / others
Any MCP client that supports stdio or streamable HTTP can connect using the same pattern.

## Recommended usage prompt

Add this to your system prompt or custom instructions:

> You have access to a shared memory tool. At the start of important conversations, call `list_memories` or `search` to load relevant context. Whenever you learn something important about the user (preferences, decisions, facts, ongoing projects), call `remember` to save it so other AIs can use it later.

## License

MIT
