"""Crowd test: many fake users at once against your own app. Plain Python 3.8+, nothing to install.

    python crowd_test.py http://127.0.0.1:8000/health                    # 1 -> 10 -> 50 users, 20 s each, 3 runs
    python crowd_test.py http://127.0.0.1:8000/health --stages 1,5 --secs 10 --runs 1
    python crowd_test.py http://127.0.0.1:8000/api/chat --post body.json # POST that JSON instead of GET
    python crowd_test.py https://staging.example.com/health --allow-host staging.example.com
    python crowd_test.py --fake-ai 8099                                  # fake AI model on :8099, costs nothing
    python crowd_test.py --cost --price-in 0.15 --price-out 0.60 --tokens-in 900 --tokens-out 250 \
                         --users 500 --requests-per-user 6 --budget 50    # example numbers: use your own

A stage starts N users; each one sends a request, waits for the answer, sends the next, until the stage ends.
PASS = in the last stage (middle of the runs): p95 <= --p95 s (default 1.0), p95 <= --growth x the first-stage p95
(default 2, so the distance to the server does not count, only slowing down under the crowd), and errors <= --errors
(0.01 = 1%). Exit code 0 = PASS, 1 = FAIL, 2 = refused.

Safety: only localhost unless you name your own host with --allow-host; at most 100 users and 60 s a stage.
Never point it at a service you do not own or run.

Fake AI model (--fake-ai PORT): answers like the OpenAI Chat Completions API (POST /v1/chat/completions, also used by
OpenRouter, Ollama and many others) and like the Anthropic Messages API (POST /v1/messages), with or without
"stream": true. Point your app's base URL at http://127.0.0.1:PORT/v1 (OpenAI clients) or http://127.0.0.1:PORT
(Anthropic clients) with any key. --fake-delay sets the answer time; --fake-status 429 or 500 makes every answer an
error, --fake-delay 60 makes it hang (pull-the-plug test).

Cost (--cost): prices per million tokens from the provider's own price page, tokens per request from one real request
(the API's usage field). Prints the cost per request, per 1,000 requests and per month at normal and busy use
(--busy times the normal requests), against --budget a month. Exit code 0 = busy use fits the budget, 1 = it does not.
"""
import argparse
import json
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOCAL = ("localhost", "127.0.0.1", "::1")
MAX_USERS, MAX_SECS = 100, 60
FAKE_TEXT = "Fake answer for a crowd test."


def host_ok(url, extra):
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    return host in LOCAL or host in {h.lower() for h in extra}


def one_stage(urls, users, secs, body, timeout):
    """Returns (latencies of good answers, errors, total)."""
    lat, err, lock = [], [0], threading.Lock()
    stop = time.monotonic() + secs
    data = json.dumps(body).encode() if body is not None else None

    def user(i):
        n = i
        while time.monotonic() < stop:
            url = urls[n % len(urls)]
            n += 1
            req = urllib.request.Request(url, data=data, method="POST" if data else "GET",  # noqa: SEC-AUDITOR (only the URLs the user passes; localhost unless --allow-host, by design)
                                         headers={"Content-Type": "application/json",
                                                  "User-Agent": "ai-built-to-last crowd test"})
            t0 = time.monotonic()
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: SEC-AUDITOR (only the URLs the user passes; localhost unless --allow-host, by design)
                    r.read()
                    good = 200 <= r.status < 400
            except (urllib.error.URLError, OSError, ValueError):
                good = False
            dt = time.monotonic() - t0
            with lock:
                if good:
                    lat.append(dt)
                else:
                    err[0] += 1

    threads = [threading.Thread(target=user, args=(i,), daemon=True) for i in range(users)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(secs + timeout + 5)
    return lat, err[0], len(lat) + err[0]


def pct(xs, p):
    if not xs:
        return float("nan")
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1))))]


def run(args):
    bad = [u for u in args.urls if not host_ok(u, args.allow_host)]
    if bad:
        print("refused: %s is not localhost. Test only what you own or run; name your own host with --allow-host"
              % ", ".join(bad))
        return 2
    stages = [int(s) for s in args.stages.split(",")]
    if max(stages) > MAX_USERS or args.secs > MAX_SECS or min(stages) < 1:
        print("refused: 1 to %d users and at most %d s a stage" % (MAX_USERS, MAX_SECS))
        return 2
    body = None
    if args.post:
        with open(args.post, encoding="utf-8") as f:
            body = json.load(f)
    results = {s: [] for s in stages}  # users -> [(p50, p95, max, error share, req/s), ...] one per run
    for r in range(args.runs):
        for s in stages:
            lat, errs, total = one_stage(args.urls, s, args.secs, body, args.timeout)
            share = errs / total if total else 1.0
            results[s].append((pct(lat, 50), pct(lat, 95), max(lat) if lat else float("nan"), share,
                               total / args.secs))
            print("run %d  %3d users  %5d req  %6.1f req/s  p50 %.3f s  p95 %.3f s  max %.3f s  errors %.1f%%"
                  % (r + 1, s, total, total / args.secs, *results[s][-1][:3], 100 * share), flush=True)
        if r + 1 < args.runs:
            time.sleep(args.pause)

    def mid(s):
        return sorted(results[s], key=lambda x: x[1])[len(results[s]) // 2]

    print("\nmiddle of %d run(s), spread = lowest-highest p95:" % args.runs)
    for s in stages:
        p95s = [x[1] for x in results[s]]
        m = mid(s)
        print("%3d users  p95 %.3f s (spread %.3f-%.3f)  p50 %.3f s  errors %.1f%%  %.1f req/s"
              % (s, m[1], min(p95s), max(p95s), m[0], 100 * m[3], m[4]))
    first, last = mid(stages[0]), mid(stages[-1])
    grow = last[1] / first[1] if first[1] > 0 else float("inf")
    ok = last[1] <= args.p95 and grow <= args.growth and last[3] <= args.errors
    print("\n%s: %d users, p95 %.3f s (limit %.2f), %.1fx the %d-user p95 (limit %.1fx), errors %.1f%% (limit %.1f%%)"
          % ("PASS" if ok else "FAIL", stages[-1], last[1], args.p95, grow, stages[0], args.growth,
             100 * last[3], 100 * args.errors))
    return 0 if ok else 1


def cost(a):
    need = {"--price-in": a.price_in, "--price-out": a.price_out, "--tokens-in": a.tokens_in,
            "--tokens-out": a.tokens_out, "--users": a.users, "--requests-per-user": a.requests_per_user}
    missing = [k for k, v in need.items() if v is None]
    if missing:
        print("cost needs " + ", ".join(missing) + " (prices per million tokens, from the provider's own page)")
        return 2
    per_req = (a.tokens_in * a.price_in + a.tokens_out * a.price_out) / 1e6
    month = per_req * a.users * a.requests_per_user * 30
    busy = month * a.busy
    print("cost per request      %.6f" % per_req)
    print("per 1,000 requests    %.4f" % (per_req * 1000))
    print("per month, normal     %.2f  (%d users x %g requests a day x 30)" % (month, a.users, a.requests_per_user))
    print("per month, busy       %.2f  (x%g)" % (busy, a.busy))
    if a.budget is None:
        return 0
    ok = busy <= a.budget
    print("\n%s: busy month %.2f vs budget %.2f (%.0f%%); set a hard cap at the provider and in code"
          % ("FITS" if ok else "OVER BUDGET", busy, a.budget, 100 * busy / a.budget if a.budget else float("inf")))
    return 0 if ok else 1


def fake_ai(port, delay, status):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def send_json(self, code, obj):
            out = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def sse(self, chunks):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            self.end_headers()
            for c in chunks:
                self.wfile.write(c.encode())
                self.wfile.flush()
            self.close_connection = True

        def do_GET(self):  # some clients list the models first
            if self.path.rstrip("/").endswith("/models"):
                self.send_json(200, {"object": "list", "data": [{"id": "fake", "object": "model",
                                                                  "type": "model", "display_name": "Fake"}]})
            else:
                self.send_json(404, {"error": {"message": "not found"}})

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            try:
                req = json.loads(self.rfile.read(n) or b"{}")
            except ValueError:
                req = {}
            anthropic = self.path.rstrip("/").endswith("/messages")
            model, stream = req.get("model", "fake"), bool(req.get("stream"))
            time.sleep(delay)
            if status != 200:
                if anthropic:
                    kind = "rate_limit_error" if status == 429 else "api_error"
                    self.send_json(status, {"type": "error", "error": {"type": kind,
                                                                       "message": "fake error %d" % status}})
                else:
                    self.send_json(status, {"error": {"message": "fake error %d" % status, "code": status}})
                return
            words = [w + " " for w in FAKE_TEXT.split(" ")]
            words[-1] = words[-1].strip()
            if anthropic and stream:
                ev = lambda name, obj: "event: %s\ndata: %s\n\n" % (name, json.dumps(obj))
                chunks = [ev("message_start", {"type": "message_start", "message": {
                    "id": "msg_fake", "type": "message", "role": "assistant", "model": model, "content": [],
                    "stop_reason": None, "stop_sequence": None,
                    "usage": {"input_tokens": 10, "output_tokens": 1}}}),
                          ev("content_block_start", {"type": "content_block_start", "index": 0,
                                                     "content_block": {"type": "text", "text": ""}})]
                chunks += [ev("content_block_delta", {"type": "content_block_delta", "index": 0,
                                                      "delta": {"type": "text_delta", "text": w}}) for w in words]
                chunks += [ev("content_block_stop", {"type": "content_block_stop", "index": 0}),
                           ev("message_delta", {"type": "message_delta",
                                                "delta": {"stop_reason": "end_turn", "stop_sequence": None},
                                                "usage": {"output_tokens": 7}}),
                           ev("message_stop", {"type": "message_stop"})]
                self.sse(chunks)
            elif anthropic:
                self.send_json(200, {"id": "msg_fake", "type": "message", "role": "assistant", "model": model,
                                     "content": [{"type": "text", "text": FAKE_TEXT}], "stop_reason": "end_turn",
                                     "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 7}})
            elif stream:
                base = {"id": "fake-1", "object": "chat.completion.chunk", "created": int(time.time()),
                        "model": model}
                chunks = []
                for i, w in enumerate(words):
                    delta = {"role": "assistant", "content": w} if i == 0 else {"content": w}
                    chunks.append("data: %s\n\n" % json.dumps(
                        dict(base, choices=[{"index": 0, "delta": delta, "finish_reason": None}])))
                chunks.append("data: %s\n\n" % json.dumps(
                    dict(base, choices=[{"index": 0, "delta": {}, "finish_reason": "stop"}])))
                chunks.append("data: [DONE]\n\n")
                self.sse(chunks)
            else:
                self.send_json(200, {
                    "id": "fake-1", "object": "chat.completion", "created": int(time.time()), "model": model,
                    "choices": [{"index": 0, "finish_reason": "stop",
                                 "message": {"role": "assistant", "content": FAKE_TEXT}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 7, "total_tokens": 17}})

        def log_message(self, *a):
            pass

    print("fake AI model on http://127.0.0.1:%d (OpenAI: /v1/chat/completions, Anthropic: /v1/messages), "
          "answers after %.1f s with status %d; Ctrl+C to stop" % (port, delay, status), flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*")
    ap.add_argument("--stages", default="1,10,50", help="users per stage, comma-separated")
    ap.add_argument("--secs", type=int, default=20, help="seconds per stage")
    ap.add_argument("--runs", type=int, default=3, help="whole test repeated; the middle run counts")
    ap.add_argument("--pause", type=float, default=10, help="seconds between runs")
    ap.add_argument("--p95", type=float, default=1.0, help="pass line: p95 seconds in the last stage")
    ap.add_argument("--growth", type=float, default=2.0, help="pass line: last-stage p95 / first-stage p95")
    ap.add_argument("--errors", type=float, default=0.01, help="pass line: error share in the last stage")
    ap.add_argument("--timeout", type=float, default=15)
    ap.add_argument("--post", help="JSON file to POST")
    ap.add_argument("--allow-host", action="append", default=[], help="a host of your own (exact name)")
    ap.add_argument("--fake-ai", type=int, metavar="PORT", help="run the fake AI model instead of a test")
    ap.add_argument("--fake-delay", type=float, default=0.8, help="seconds before the fake model answers")
    ap.add_argument("--fake-status", type=int, default=200, help="e.g. 429 or 500 to fake an error")
    ap.add_argument("--cost", action="store_true", help="print the AI cost per month instead of a test")
    ap.add_argument("--price-in", type=float, help="price per million input tokens")
    ap.add_argument("--price-out", type=float, help="price per million output tokens")
    ap.add_argument("--tokens-in", type=int, help="input tokens per request (prompt + history)")
    ap.add_argument("--tokens-out", type=int, help="output tokens per request")
    ap.add_argument("--users", type=int, help="active users a day")
    ap.add_argument("--requests-per-user", type=float, help="AI requests per user a day")
    ap.add_argument("--busy", type=float, default=3, help="busy use = this many times normal (default 3)")
    ap.add_argument("--budget", type=float, help="monthly budget, same currency as the prices")
    a = ap.parse_args(argv)
    if a.cost:
        return cost(a)
    if a.fake_ai:
        try:
            fake_ai(a.fake_ai, a.fake_delay, a.fake_status)
        except KeyboardInterrupt:
            pass
        return 0
    if not a.urls:
        ap.error("give at least one URL, or --fake-ai PORT")
    return run(a)


if __name__ == "__main__":
    sys.exit(main())
