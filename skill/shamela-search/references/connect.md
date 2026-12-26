# Connect a chat program (MCP)

The search program (`scripts/server.py`) must be running on the same computer. The easiest way: click “Connect my AI” on its web page, there is the finished text with the right paths (also for the Windows installation). By hand: replace the path with the full path of this folder. `mcp_server.py` needs only Python, no extra packages.

Programs with a JSON configuration, for example LM Studio (`Install > Edit mcp.json`) or Claude Desktop (`claude_desktop_config.json`):
```json
{"mcpServers": {"shamela": {"command": "python3", "args": ["/FULL/PATH/shamela-search/scripts/mcp_server.py"]}}}
```

Claude Code:
```
claude mcp add shamela -- python3 /FULL/PATH/shamela-search/scripts/mcp_server.py
```

Codex and the ChatGPT desktop app share `~/.codex/config.toml`:
```
codex mcp add shamela -- python3 /FULL/PATH/shamela-search/scripts/mcp_server.py
```

As a skill, without MCP: copy the whole folder `shamela-search` to `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex).

If the program does not take over the rules by itself, copy `answer_rules.txt` into its field for the system prompt.

**ChatGPT in the browser** cannot start a program on your computer. It needs a server with a public HTTPS address or a secure tunnel, and according to OpenAI's help page (read on 25 December 2026) a Business, Enterprise or Edu plan. This connection does not support that.

**Privacy:** with a cloud model, your question and the passages found are sent to its provider. With a local model everything stays on your computer.

**Tested so far:** only our own test client with a local model. The programs named above have not been tested yet.
