# claude-mem Skill

Stdlib-only Python CLI (`scripts/claude_mem.py`) and verified MCP integration guide for [Claude-Mem](https://github.com/thedotmack/claude-mem) (`Apache-2.0`).

## Features

- **3-step progressive disclosure:** `search` (`GET /api/search?format=json` + `POST /api/context/semantic` when `len >= 3`) -> `timeline` (`GET /api/timeline` with `anchor` XOR `query`) -> `observations` (`POST /api/observations/batch` with `countAccess: false`).
- **Strict project isolation:** Fail-closed non-empty `--project` requirement plus defensive client-side filtering of returned rows.
- **Opt-in durable saves with redaction:** `save` requires `--confirm` and redacts `<private>...</private>` blocks plus API keys, GitHub/Google/AWS/Slack/Bearer tokens, and PEM private key blocks before sending `POST /api/memory/save`.
- **Loopback pinning & header hygiene:** Restricts worker URLs to `127.0.0.1` / `localhost` / `::1`, supports optional `CLAUDE_MEM_TOKEN` (`X-Claude-Mem-Token` and `Authorization: Bearer`), omits `Origin`/`Referer`, and degrades gracefully (`{"ok": false, "offline": true}`) when the worker is offline.

## Quick Verification

```bash
python3 scripts/claude_mem.py --help
python3 scripts/claude_mem.py --sample --json
python3 -m unittest discover -s evals -v
```
