# claude-mem

Persistent cross-session memory integration for AI coding agents powered by [Claude-Mem](https://github.com/thedotmack/claude-mem) (`Apache-2.0`). Implements 3-step progressive disclosure (`search` -> `timeline` -> `get_observations`), strict per-project isolation, `<private>` and secret redaction before opt-in saves, and graceful offline fallback.

## Transports

1. **Local Worker HTTP API (`http://127.0.0.1:37777`):** Executed directly by `skills/claude-mem/scripts/claude_mem.py` (Python 3 stdlib only, zero pip dependencies).
2. **Local Stdio MCP:** `npx -y claude-mem@17.18.1 mcp` (Node `^20.19.0 || >=22.12.0` + Bun `>=1.2.16`; zero API key for local SQLite/FTS5 reads).
3. **Hosted Streamable-HTTP MCP:** `https://cmem.ai/api/mcp` (OAuth 2.1 PKCE + RFC 7591 DCR at `https://cmem.ai/oauth/register`).

## Quickstart

```bash
# Offline deterministic sample check
python3 skills/claude-mem/scripts/claude_mem.py --sample --json

# Probe local worker health
python3 skills/claude-mem/scripts/claude_mem.py health --json

# Recall project-scoped memories via 3-step progressive disclosure
python3 skills/claude-mem/scripts/claude_mem.py recall --project my-app --query "auth rotation" --json

# Opt-in save (redacts <private> blocks and secrets before POST /api/memory/save)
python3 skills/claude-mem/scripts/claude_mem.py save --project my-app --title "Auth rotation" --text "Rotate JWT signing keys weekly" --confirm --json

# Run offline unit and loopback HTTP mock tests
python3 -m unittest discover -s skills/claude-mem/evals -v
```
