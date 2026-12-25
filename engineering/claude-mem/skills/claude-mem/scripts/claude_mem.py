#!/usr/bin/env python3
"""Claude-Mem progressive-disclosure CLI client (Python 3 stdlib only).

Connects to the local Claude-Mem worker HTTP API (http://127.0.0.1:37777):
  - GET  /api/health
  - GET  /api/search?format=json
  - POST /api/context/semantic     (fallback only when len(query) >= 3)
  - GET  /api/timeline             (anchor OR query, mutually exclusive)
  - POST /api/observations/batch   (countAccess: false)
  - POST /api/memory/save          (opt-in --confirm, redacts secrets first)

Supports --sample --json for deterministic offline smoke verification.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import urllib.parse
from typing import Any

DEFAULT_WORKER_URL = "http://127.0.0.1:37777"
DEFAULT_TIMEOUT = 5.0
MAX_LIMIT = 50
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1"}

PRIVATE_BLOCK_RE = re.compile(
    r"<private\b[^>]*>(?:(?!</?private\b).)*?</private\s*>",
    re.IGNORECASE | re.DOTALL,
)
PRIVATE_UNCLOSED_RE = re.compile(r"<private\b[^>]*>[\s\S]*$", re.IGNORECASE)
SECRET_PATTERNS = [
    (
        re.compile(
            r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"
        ),
        "[REDACTED_PRIVATE_KEY]",
    ),
    (re.compile(r"\bsk-(?:proj-|ant-|live-|test-)?[A-Za-z0-9_-]{16,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "[REDACTED_GITHUB_TOKEN]"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"), "[REDACTED_GOOGLE_KEY]"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "[REDACTED_AWS_KEY]"),
    (re.compile(r"\bxox[bpas]-[A-Za-z0-9-]{10,}\b"), "[REDACTED_SLACK_TOKEN]"),
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{16,}\b"), "Bearer [REDACTED_TOKEN]"),
]

HASH_ID_RE = re.compile(r"(?:^|\s)#(\d+)\b")
CLOSING_DELIM_RE = re.compile(r"</claude-mem-context>", re.IGNORECASE)


def validate_project(project: str | None) -> str:
    value = (project or "").strip()
    if not value:
        raise ValueError("project must be a non-empty string for strict workspace isolation")
    return value


def validate_worker_url(raw_url: str | None) -> str:
    url = (raw_url or DEFAULT_WORKER_URL).strip().rstrip("/")
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"unsupported worker URL scheme: {parsed.scheme!r}")
    host = (parsed.hostname or "").lower()
    if host not in LOOPBACK_HOSTS:
        raise ValueError(
            f"worker URL host {host!r} is not loopback; local worker must run on 127.0.0.1 or localhost"
        )
    if parsed.path not in ("", "/"):
        raise ValueError(f"worker URL must not include a base path: {parsed.path!r}")
    return url


def redact_sensitive(text: str) -> tuple[str, int]:
    """Strip nested <private>...</private> blocks and common secret tokens before saving."""
    redactions = 0
    cleaned = text
    while True:
        cleaned, n_priv = PRIVATE_BLOCK_RE.subn("[REDACTED_PRIVATE]", cleaned)
        if n_priv == 0:
            break
        redactions += n_priv
    cleaned, n_unclosed = PRIVATE_UNCLOSED_RE.subn("[REDACTED_PRIVATE]", cleaned)
    redactions += n_unclosed
    for pattern, replacement in SECRET_PATTERNS:
        cleaned, n_sec = pattern.subn(replacement, cleaned)
        redactions += n_sec
    return cleaned, redactions


def redact_metadata(value: Any) -> tuple[Any, int]:
    """Recursively redact strings inside save metadata payloads."""
    if isinstance(value, str):
        return redact_sensitive(value)
    if isinstance(value, list):
        out: list[Any] = []
        total = 0
        for item in value:
            cleaned_item, n = redact_metadata(item)
            out.append(cleaned_item)
            total += n
        return out, total
    if isinstance(value, dict):
        out_dict: dict[Any, Any] = {}
        total = 0
        for k, v in value.items():
            clean_k, nk = redact_sensitive(k) if isinstance(k, str) else (k, 0)
            clean_v, nv = redact_metadata(v)
            out_dict[clean_k] = clean_v
            total += nk + nv
        return out_dict, total
    return value, 0


def parse_hash_ids(text: str) -> list[int]:
    seen: set[int] = set()
    ordered: list[int] = []
    for match in HASH_ID_RE.finditer(text or ""):
        obs_id = int(match.group(1))
        if obs_id not in seen:
            seen.add(obs_id)
            ordered.append(obs_id)
    return ordered


def filter_observations_by_project(rows: Any, project: str) -> list[dict[str, Any]]:
    if isinstance(rows, dict) and isinstance(rows.get("observations"), list):
        items = rows["observations"]
    elif isinstance(rows, list):
        items = rows
    else:
        items = []

    filtered: list[dict[str, Any]] = []
    for row in items:
        if not isinstance(row, dict):
            continue
        row_project = row.get("project")
        if row_project is not None and str(row_project).strip() != project:
            continue
        filtered.append(row)
    return filtered


def build_context_block(project: str, observations: list[dict[str, Any]]) -> str:
    lines = []
    for obs in observations:
        oid = obs.get("id", "?")
        title = CLOSING_DELIM_RE.sub("", str(obs.get("title") or obs.get("type") or "memory"))
        body = CLOSING_DELIM_RE.sub(
            "", str(obs.get("text") or obs.get("narrative") or obs.get("facts") or "")
        )
        lines.append(f"- #{oid} {title}: {body[:400]}".strip())

    safe_project = CLOSING_DELIM_RE.sub("", project).replace('"', "'")
    return (
        f'<claude-mem-context project="{safe_project}">\n'
        + ("\n".join(lines) if lines else "(no matching observations)")
        + "\n</claude-mem-context>"
    )


def run_sample() -> dict[str, Any]:
    """Deterministic offline sample showing 3-step progressive disclosure + redaction."""
    project = "sample-workspace"
    raw_note = "Decision: enable FTS5 progressive disclosure. <private>internal note</private>"
    redacted_note, redactions = redact_sensitive(raw_note)
    sample_observations = filter_observations_by_project(
        [
            {
                "id": 101,
                "title": "JWT signing key rotation",
                "text": "Rotate JWT signing keys weekly via KMS.",
                "project": project,
            },
            {
                "id": 999,
                "title": "Other workspace entry",
                "text": "Must be excluded by project isolation.",
                "project": "unrelated-workspace",
            },
        ],
        project=project,
    )
    return {
        "ok": True,
        "sample": True,
        "project": project,
        "transports": {
            "worker_http": DEFAULT_WORKER_URL,
            "stdio_mcp": "npx -y claude-mem@17.18.1 mcp",
            "hosted_mcp": "https://cmem.ai/api/mcp",
        },
        "progressive_disclosure": {
            "step1_search": {"endpoint": "/api/search?format=json", "ids": [101]},
            "step2_timeline": {"endpoint": "/api/timeline", "anchor": 101, "ids": [100, 101, 102]},
            "step3_observations": {
                "endpoint": "/api/observations/batch",
                "countAccess": False,
                "filtered_count": len(sample_observations),
            },
        },
        "observations": sample_observations,
        "context_block": build_context_block(project, sample_observations),
        "save_redaction_preview": {"redacted_text": redacted_note, "redactions": redactions},
    }


class ClaudeMemClient:
    def __init__(
        self,
        worker_url: str | None = None,
        token: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        self.worker_url = validate_worker_url(
            worker_url if worker_url is not None else os.environ.get("CLAUDE_MEM_WORKER_URL")
        )
        parsed = urllib.parse.urlparse(self.worker_url)
        self._scheme = parsed.scheme
        self._host = parsed.hostname or "127.0.0.1"
        self._port = parsed.port or (443 if self._scheme == "https" else 80)
        raw_tok = token if token is not None else os.environ.get("CLAUDE_MEM_TOKEN")  # noqa: SEC-AUDITOR — optional loopback worker auth
        self.token = (raw_tok or "").strip()
        self.timeout = max(0.5, float(timeout))

    def _headers(self, has_body: bool) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if has_body:
            headers["Content-Type"] = "application/json"
        if self.token:
            headers["X-Claude-Mem-Token"] = self.token
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        target = path
        if params:
            clean_params = {k: v for k, v in params.items() if v is not None and v != ""}
            if clean_params:
                target = f"{target}?{urllib.parse.urlencode(clean_params)}"

        body_bytes = json.dumps(payload).encode("utf-8") if payload is not None else None
        conn_cls = http.client.HTTPSConnection if self._scheme == "https" else http.client.HTTPConnection
        conn = conn_cls(self._host, self._port, timeout=self.timeout)
        try:
            conn.request(
                method,
                target,
                body=body_bytes,
                headers=self._headers(has_body=payload is not None),
            )
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8", errors="replace")
            if resp.status >= 400:
                return {
                    "ok": False,
                    "offline": False,
                    "status": resp.status,
                    "error": f"HTTP {resp.status}: {raw[:300] or resp.reason}",
                }
            parsed = json.loads(raw) if raw.strip() else {}
            return {"ok": True, "offline": False, "status": resp.status, "data": parsed}
        except (http.client.HTTPException, TimeoutError, OSError, json.JSONDecodeError) as exc:
            return {
                "ok": False,
                "offline": True,
                "status": None,
                "error": f"Claude-Mem worker unreachable at {self.worker_url}: {exc}",
            }
        finally:
            conn.close()

    def health(self) -> dict[str, Any]:
        res = self._request("GET", "/api/health")
        if not res["ok"]:
            return {
                "ok": False,
                "offline": res["offline"],
                "worker_url": self.worker_url,
                "error": res["error"],
            }
        return {
            "ok": True,
            "offline": False,
            "worker_url": self.worker_url,
            "health": res["data"],
        }

    def search(
        self,
        query: str,
        project: str,
        limit: int = 10,
        obs_type: str | None = None,
        use_semantic_fallback: bool = True,
    ) -> dict[str, Any]:
        project = validate_project(project)
        limit = max(1, min(int(limit), MAX_LIMIT))
        res = self._request(
            "GET",
            "/api/search",
            params={
                "format": "json",
                "query": query,
                "project": project,
                "limit": limit,
                "type": obs_type,
            },
        )
        if not res["ok"]:
            return {
                "ok": False,
                "offline": res["offline"],
                "project": project,
                "query": query,
                "ids": [],
                "observations": [],
                "source": "offline" if res["offline"] else "search",
                "error": res["error"],
            }

        data = res["data"] if isinstance(res["data"], dict) else {}
        observations = filter_observations_by_project(data.get("observations", []), project)
        ids = [int(o["id"]) for o in observations if isinstance(o.get("id"), int)]
        source = "search"
        semantic_context = None

        if not ids and use_semantic_fallback and len(query.strip()) >= 3:
            sem = self._request(
                "POST",
                "/api/context/semantic",
                payload={"q": query, "project": project, "limit": limit, "format": "index"},
            )
            if sem["ok"] and isinstance(sem["data"], dict):
                semantic_context = str(sem["data"].get("context") or "")
                parsed_ids = parse_hash_ids(semantic_context)
                if parsed_ids:
                    ids = parsed_ids[:limit]
                    source = "semantic"

        return {
            "ok": True,
            "offline": False,
            "project": project,
            "query": query,
            "source": source,
            "ids": ids,
            "observations": observations,
            "semantic_context": semantic_context,
            "totalResults": data.get("totalResults", len(observations)),
        }

    def timeline(
        self,
        project: str,
        anchor: int | None = None,
        query: str | None = None,
        depth_before: int = 3,
        depth_after: int = 3,
    ) -> dict[str, Any]:
        project = validate_project(project)
        if anchor is not None and query is not None:
            raise ValueError("anchor and query are mutually exclusive for GET /api/timeline")
        if anchor is None and not (query and query.strip()):
            raise ValueError("either anchor or non-empty query is required for GET /api/timeline")

        params: dict[str, Any] = {
            "project": project,
            "depth_before": max(0, min(int(depth_before), 20)),
            "depth_after": max(0, min(int(depth_after), 20)),
        }
        if anchor is not None:
            params["anchor"] = int(anchor)
        else:
            params["query"] = query.strip()

        res = self._request("GET", "/api/timeline", params=params)
        if not res["ok"]:
            return {
                "ok": False,
                "offline": res["offline"],
                "project": project,
                "text": "",
                "ids": [],
                "error": res["error"],
            }

        data = res["data"] if isinstance(res["data"], dict) else {}
        content = data.get("content")
        text = ""
        if isinstance(content, list) and content and isinstance(content[0], dict):
            text = str(content[0].get("text") or "")
        return {
            "ok": True,
            "offline": False,
            "project": project,
            "text": text,
            "ids": parse_hash_ids(text),
        }

    def get_observations(
        self,
        ids: list[int],
        project: str,
        limit: int = 10,
    ) -> dict[str, Any]:
        project = validate_project(project)
        clean_ids = [int(i) for i in ids if int(i) > 0]
        if not clean_ids:
            return {"ok": True, "offline": False, "project": project, "observations": []}

        limit = max(1, min(int(limit), MAX_LIMIT))
        res = self._request(
            "POST",
            "/api/observations/batch",
            payload={
                "ids": clean_ids[:limit],
                "project": project,
                "countAccess": False,
                "limit": limit,
            },
        )
        if not res["ok"]:
            return {
                "ok": False,
                "offline": res["offline"],
                "project": project,
                "observations": [],
                "error": res["error"],
            }

        observations = filter_observations_by_project(res["data"], project)
        return {"ok": True, "offline": False, "project": project, "observations": observations}

    def recall(
        self,
        query: str,
        project: str,
        limit: int = 5,
        depth_before: int = 2,
        depth_after: int = 2,
        obs_type: str | None = None,
    ) -> dict[str, Any]:
        project = validate_project(project)
        step1 = self.search(query=query, project=project, limit=limit, obs_type=obs_type)
        if not step1["ok"]:
            return {
                "ok": False,
                "offline": step1["offline"],
                "project": project,
                "query": query,
                "observations": [],
                "timeline": None,
                "context_block": "",
                "error": step1.get("error"),
            }

        ids = list(step1["ids"])
        timeline_res = None
        if ids:
            timeline_res = self.timeline(
                project=project,
                anchor=ids[0],
                depth_before=depth_before,
                depth_after=depth_after,
            )
            if timeline_res["ok"]:
                for tid in timeline_res["ids"]:
                    if tid not in ids:
                        ids.append(tid)

        step3 = self.get_observations(ids=ids[:limit], project=project, limit=limit)
        if not step3["ok"]:
            return {
                "ok": False,
                "offline": step3["offline"],
                "project": project,
                "query": query,
                "observations": [],
                "timeline": timeline_res,
                "context_block": "",
                "error": step3.get("error"),
            }

        observations = step3["observations"]
        return {
            "ok": True,
            "offline": False,
            "project": project,
            "query": query,
            "source": step1["source"],
            "ids": [obs.get("id") for obs in observations if obs.get("id") is not None],
            "timeline": timeline_res,
            "observations": observations,
            "context_block": build_context_block(project, observations),
        }

    def save_memory(
        self,
        text: str,
        project: str,
        title: str | None = None,
        metadata: dict[str, Any] | None = None,
        confirm: bool = False,
    ) -> dict[str, Any]:
        project = validate_project(project)
        if not confirm:
            raise ValueError("save_memory requires explicit --confirm opt-in")
        if not (text and text.strip()):
            raise ValueError("text must be non-empty")

        clean_text, n_text = redact_sensitive(text.strip())
        clean_title, n_title = redact_sensitive((title or "").strip())
        clean_meta, n_meta = redact_metadata(metadata) if metadata else (None, 0)
        total_redactions = n_text + n_title + n_meta
        payload: dict[str, Any] = {"text": clean_text, "project": project}
        if clean_title:
            payload["title"] = clean_title
        if clean_meta:
            payload["metadata"] = clean_meta

        res = self._request("POST", "/api/memory/save", payload=payload)
        if not res["ok"]:
            return {
                "ok": False,
                "offline": res["offline"],
                "project": project,
                "redactions": total_redactions,
                "error": res["error"],
            }
        return {
            "ok": True,
            "offline": False,
            "project": project,
            "redactions": total_redactions,
            "result": res["data"],
        }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Progressive-disclosure CLI for the local Claude-Mem worker HTTP API."
    )
    parser.add_argument(
        "--worker-url",
        default=None,
        help=f"Loopback worker base URL (default: $CLAUDE_MEM_WORKER_URL or {DEFAULT_WORKER_URL})",
    )
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="HTTP timeout in seconds")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Run built-in deterministic offline sample without contacting a worker",
    )

    sub = parser.add_subparsers(dest="command", required=False)

    sub.add_parser("health", help="Check local Claude-Mem worker health (GET /api/health)")

    p_search = sub.add_parser("search", help="Step 1 index search with >=3-char semantic fallback")
    p_search.add_argument("--project", required=True, help="Workspace/project scope (required)")
    p_search.add_argument("--query", required=True, help="Search query")
    p_search.add_argument("--limit", type=int, default=10, help="Max results (default 10)")
    p_search.add_argument("--type", dest="obs_type", default=None, help="Optional observation type filter")
    p_search.add_argument("--no-semantic", action="store_true", help="Disable /api/context/semantic fallback")

    p_tl = sub.add_parser("timeline", help="Step 2 chronological context around an anchor or query")
    p_tl.add_argument("--project", required=True, help="Workspace/project scope (required)")
    tl_group = p_tl.add_mutually_exclusive_group(required=True)
    tl_group.add_argument("--anchor", type=int, help="Anchor observation ID (mutually exclusive with --query)")
    tl_group.add_argument("--query", help="Search query anchor (mutually exclusive with --anchor)")
    p_tl.add_argument("--depth-before", type=int, default=3, help="Entries before anchor")
    p_tl.add_argument("--depth-after", type=int, default=3, help="Entries after anchor")

    p_obs = sub.add_parser("observations", help="Step 3 batch observation fetch (countAccess=false)")
    p_obs.add_argument("--project", required=True, help="Workspace/project scope (required)")
    p_obs.add_argument("--ids", required=True, nargs="+", type=int, help="Observation IDs to fetch")
    p_obs.add_argument("--limit", type=int, default=10, help="Max observations")

    p_rec = sub.add_parser("recall", help="Run full 3-step progressive disclosure (search -> timeline -> batch)")
    p_rec.add_argument("--project", required=True, help="Workspace/project scope (required)")
    p_rec.add_argument("--query", required=True, help="Search query")
    p_rec.add_argument("--limit", type=int, default=5, help="Max observations to fetch")
    p_rec.add_argument("--depth-before", type=int, default=2, help="Timeline depth before")
    p_rec.add_argument("--depth-after", type=int, default=2, help="Timeline depth after")
    p_rec.add_argument("--type", dest="obs_type", default=None, help="Optional observation type filter")

    p_save = sub.add_parser("save", help="Opt-in durable save with <private> and secret redaction")
    p_save.add_argument("--project", required=True, help="Workspace/project scope (required)")
    p_save.add_argument("--text", required=True, help="Memory text to save")
    p_save.add_argument("--title", default=None, help="Short descriptive title")
    p_save.add_argument("--confirm", action="store_true", help="Explicit opt-in flag required to write")

    return parser


def _print_result(out: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return
    if out.get("context_block"):
        print(out["context_block"])
    elif out.get("offline"):
        print(f"Claude-Mem worker offline: {out.get('error', 'unreachable')}")
    elif out.get("ok"):
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"Error: {out.get('error', 'unknown error')}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.sample:
        out = run_sample()
        _print_result(out, as_json=True if args.json else False)
        return 0

    if not args.command:
        parser.print_help()
        return 2

    try:
        client = ClaudeMemClient(worker_url=args.worker_url, timeout=args.timeout)
        if args.command == "health":
            out = client.health()
        elif args.command == "search":
            out = client.search(
                query=args.query,
                project=args.project,
                limit=args.limit,
                obs_type=args.obs_type,
                use_semantic_fallback=not args.no_semantic,
            )
        elif args.command == "timeline":
            out = client.timeline(
                project=args.project,
                anchor=args.anchor,
                query=args.query,
                depth_before=args.depth_before,
                depth_after=args.depth_after,
            )
        elif args.command == "observations":
            out = client.get_observations(ids=args.ids, project=args.project, limit=args.limit)
        elif args.command == "recall":
            out = client.recall(
                query=args.query,
                project=args.project,
                limit=args.limit,
                depth_before=args.depth_before,
                depth_after=args.depth_after,
                obs_type=args.obs_type,
            )
        elif args.command == "save":
            out = client.save_memory(
                text=args.text,
                project=args.project,
                title=args.title,
                confirm=args.confirm,
            )
        else:
            parser.print_help()
            return 2
    except ValueError as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        else:
            print(f"Validation error: {exc}", file=sys.stderr)
        return 2

    _print_result(out, as_json=args.json)
    if not out.get("ok") and not out.get("offline"):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
