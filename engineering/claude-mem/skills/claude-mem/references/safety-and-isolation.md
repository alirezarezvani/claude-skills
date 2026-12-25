# Safety, Isolation, and Privacy Guarantees

1. **Fail-closed project isolation:** Empty or whitespace-only `--project` values raise `ValueError` and exit `2`. Returned observations with a mismatched `project` field are filtered out defensively.
2. **Loopback-only worker URL:** `validate_worker_url()` permits only `127.0.0.1`, `localhost`, and `::1` so memory payloads cannot be redirected to remote hosts.
3. **Read hygiene (`countAccess: false`):** Automated `POST /api/observations/batch` calls always send `"countAccess": false` so background recall never inflates observation relevance scores.
4. **Opt-in durable saves with redaction:** `save` requires `--confirm` and passes both `text` and `title` through `redact_sensitive()` to strip `<private>...</private>` blocks and mask API keys, GitHub/Google/AWS/Slack/Bearer tokens, and PEM private keys before calling `POST /api/memory/save`.
5. **Delimiter sanitization:** `build_context_block()` strips embedded `</claude-mem-context>` tags from titles and bodies before wrapping recalled memories.
6. **Zero direct SQLite access:** All reads and writes go through the worker HTTP API or the official MCP server.
7. **Graceful offline fallback:** When the local worker is unreachable, read commands return `{"ok": false, "offline": true}` and exit `0`.
