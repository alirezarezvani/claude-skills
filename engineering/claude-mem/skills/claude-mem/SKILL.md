---
name: "claude-mem"
description: "Persistent cross-session agent memory via Claude-Mem 3-step progressive disclosure (search, timeline, get_observations) over local worker HTTP API or MCP (stdio and OAuth 2.1 Streamable-HTTP). Use when recalling prior project decisions, inspecting observation timelines, saving durable notes with secret redaction, or configuring claude-mem MCP."
---

# Claude-Mem

Retrieve and persist cross-session project memory using [Claude-Mem](https://github.com/thedotmack/claude-mem) with 3-step progressive disclosure (`search` -> `timeline` -> `get_observations`), strict per-project isolation, secret redaction before any opt-in save, and graceful offline fallback.

## Overview

Long-running coding sessions lose architectural decisions, verified fixes, and constraints across context resets. Loading raw transcripts wastes tokens and mixes unrelated workspaces. This skill provides an executable Python 3 standard-library CLI (`scripts/claude_mem.py`) and verified MCP transport configurations so agents:

1. Probe worker health non-blockingly (`GET /api/health`) and degrade cleanly when offline.
2. Fetch compact index handles first (`GET /api/search?format=json`, falling back to `POST /api/context/semantic` when `len(query.strip()) >= 3`).
3. Expand only the relevant chronological window (`GET /api/timeline` with `anchor` XOR `query`).
4. Fetch full observations (`POST /api/observations/batch` with `countAccess: false`) filtered strictly to the active `--project`.
5. Persist user-approved decisions only on explicit opt-in (`POST /api/memory/save` via `--confirm`), redacting `<private>` blocks and secret tokens before sending.

## Proactive Triggers

- User asks what was decided in a previous session for the current project or workspace
- User asks to recall why a past fix, migration, or configuration choice was made
- User starts debugging a recurring issue and needs prior project-scoped observations
- User asks to save or remember a verified architectural decision or runbook note
- User asks how to configure Claude-Mem MCP (`claude-mem@17.18.1` stdio or `cmem.ai` OAuth 2.1)

## Output Artifacts

- `health` JSON status probe (`ok`, `offline`, `worker_url`, `health`)
- `search` JSON index payload (`ids`, `observations`, `source` = `search` or `semantic`)
- `timeline` JSON chronological window (`ids`, `text`)
- `observations` JSON batch records filtered strictly by `project`
- `recall` delimited `<claude-mem-context project="...">...</claude-mem-context>` block + structured JSON
- `save` redacted confirmation payload (`ok`, `redactions`, `result`)

## Quick Start

Verify the CLI offline first using the built-in `--sample` mode, then probe the local worker:

```bash
python3 scripts/claude_mem.py --sample --json
python3 scripts/claude_mem.py health --json
python3 scripts/claude_mem.py recall --project my-app --query "auth rotation" --limit 5 --json
```

If the local worker at `http://127.0.0.1:37777` is not running, read commands exit `0` with `{"ok": false, "offline": true}` so the session continues uninterrupted.

## Workflow

Follow the verified 3-step progressive disclosure pipeline documented in [references/api-and-mcp.md](references/api-and-mcp.md):

### Step 1: Index Discovery (`search`)

```bash
python3 scripts/claude_mem.py search --project my-app --query "auth rotation" --limit 10 --json
```

- Calls `GET /api/search?format=json` scoped strictly to `--project`.
- If FTS returns zero IDs and `len(query.strip()) >= 3`, automatically falls back to `POST /api/context/semantic` (`{"q": ..., "project": ..., "limit": ..., "format": "index"}`) and parses `#<id>` observation handles from `context`.

### Step 2: Chronological Context (`timeline`)

```bash
python3 scripts/claude_mem.py timeline --project my-app --anchor 101 --depth-before 3 --depth-after 3 --json
```

- Calls `GET /api/timeline` with `--project` and either `--anchor` or `--query`.
- Enforces mutual exclusivity between `anchor` and `query` (never passes both).

### Step 3: Batch Observation Fetch (`observations` or `recall`)

```bash
python3 scripts/claude_mem.py observations --project my-app --ids 100 101 102 --json
python3 scripts/claude_mem.py recall --project my-app --query "auth rotation" --limit 5 --json
```

- Calls `POST /api/observations/batch` with `"countAccess": false` so background reads never inflate relevance counts.
- Accepts both JSON array `[...]` and `{"observations": [...]}` responses.
- Defensively discards any returned row whose `project` differs from `--project`.
- `recall` executes Steps 1–3 end-to-end and wraps results in `<claude-mem-context project="...">...</claude-mem-context>`, stripping any embedded closing `</claude-mem-context>` tags.

### Step 4: Opt-In Durable Save (`save`)

Only run when the user explicitly requests remembering a decision or fix, passing `--confirm`:

```bash
python3 scripts/claude_mem.py save \
  --project my-app \
  --title "Auth rotation" \
  --text "Rotate JWT signing keys weekly via KMS." \
  --confirm \
  --json
```

Before sending `POST /api/memory/save`, `redact_sensitive()` strips `<private>...</private>` blocks and masks OpenAI/Anthropic keys, GitHub/Google/AWS/Slack/Bearer tokens, and PEM private keys (see [references/safety-and-isolation.md](references/safety-and-isolation.md)).

## MCP Integration

When the host environment supports MCP directly, configure either verified transport from [references/api-and-mcp.md](references/api-and-mcp.md):

- **Local stdio MCP (zero API key for local SQLite/FTS5 reads):**

```json
{
  "mcpServers": {
    "claude-mem": {
      "command": "npx",
      "args": ["-y", "claude-mem@17.18.1", "mcp"]
    }
  }
}
```

Requires Node `^20.19.0 || >=22.12.0` and Bun `>=1.2.16`. Run `npx claude-mem@17.18.1 install` once to initialize hooks and the worker.

- **Hosted Streamable-HTTP MCP (OAuth 2.1 PKCE + RFC 7591 DCR):**

```json
{
  "mcpServers": {
    "claude-mem-cloud": {
      "type": "http",
      "url": "https://cmem.ai/api/mcp"
    }
  }
}
```

## Anti-Patterns

- Never skip progressive disclosure by dumping raw transcripts or unbounded observation lists into context.
- Never omit `--project` or pass an empty project string; cross-workspace leakage fails closed.
- Never pass both `anchor` and `query` to `GET /api/timeline`.
- Never set `countAccess: true` on automated background observation fetches.
- Never auto-save every turn silently or send unredacted `<private>` blocks and credentials to `POST /api/memory/save`.
- Never read or write the local SQLite database file directly; always go through the worker HTTP API or MCP server.
- Never emit `Origin` or `Referer` headers to `127.0.0.1:37777` (triggers `403` on the worker's CSRF check).

## References

- [references/api-and-mcp.md](references/api-and-mcp.md): HTTP routes, response schemas, and MCP server configs.
- [references/safety-and-isolation.md](references/safety-and-isolation.md): Project isolation, redaction, loopback pinning, and offline invariants.

## Cross-References and Related Skills

- **`agent-memory`**: Four-tier L0–L3 local markdown promotion ladder (`CLAUDE.md` adoption gates). Use `agent-memory` when managing staged `CLAUDE.md` promotion rules; use `claude-mem` when querying or persisting cross-session observations through the Claude-Mem worker HTTP API or MCP.
- **`memory-engineering`**: Cost, architecture, density, and forgetting-policy linter for memory designs. Use `memory-engineering` when auditing a memory architecture; use `claude-mem` for live cross-session recall and storage.
- **`agent-run-forensics`**: Inspects recorded transcripts from past agent runs. Use `agent-run-forensics` for post-mortem run auditing; use `claude-mem` for live session memory recall.
- **`mcp-server-builder`**: Scaffolds new custom MCP servers. Use `mcp-server-builder` to build a new server; use `claude-mem` to connect to the existing Claude-Mem server.
