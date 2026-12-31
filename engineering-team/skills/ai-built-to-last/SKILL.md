---
name: "ai-built-to-last"
description: "Use before a launch, a paid promotion or a scaling rewrite of an app, site or API built with AI coding tools, or when someone asks \"will it hold?\", \"how many users can it take?\" or \"what will the AI cost per month?\". Covers a stdlib-only crowd test with a fake AI model, a pull-the-plug test, AI cost and budget caps, and honest speed numbers."
---

# AI Built to Last

## Overview

AI coding tools write apps that work for one user on one laptop. Three things usually go unchecked: many users at the
same time, one part breaking, and what the AI costs once real people use it. This skill adds those checks and keeps
design advice tied to measured results instead of what "everyone says". It bundles `scripts/crowd_test.py` (Python
3.8+, standard library only): a staged load test that refuses hosts you have not named, a fake OpenAI/Anthropic
endpoint so AI features can be load-tested for free, and a monthly AI cost calculator.

## Proactive Triggers

- The user says the app is "ready to launch", or plans a paid ad, a promotion or a press mention.
- The user wants to add a cache, more servers, microservices, sharding, serverless, or to switch language or model "for speed".
- A new AI feature is about to be built or its model changed, with no cost per request written down.
- Users report "slow" or "down" under load, or a free host sleeps and wakes.
- A design doc claims a speed gain without a before/after measurement.

## Rules

1. **Crowd test before a launch, a paid promotion or a "scale" change.** Run `scripts/crowd_test.py` against a local
   or staging copy you own (section 3). No design change for speed without a crowd test that shows the need.
2. **Never call a paid AI model in a crowd test.** Start the fake model (`--fake-ai PORT`) and point the app's AI base
   URL at it.
3. **Pull-the-plug test for each part** before launch (section 4): switch off one thing at a time on a local or test
   copy, never on live user data.
4. **Speed numbers are the middle of 3 runs**, with the spread (lowest–highest) and the machine (server plan, CPU, RAM,
   phone model). A change counts as faster only if its middle run beats the old spread. Results move about ±10%
   between identical runs.
5. **Scale one step at a time, only when a crowd test shows the limit:** one server → database indexes or a cache →
   a bigger server → more servers (for uptime) → split into services. Write down why for each step.
6. **Decide per product what matters more: staying up or speed.** More servers and more databases buy uptime, not
   speed. An app that must work offline needs a plug test for "no internet", not a bigger server.
7. **When a test fails, find what ran out first** (CPU, database, memory, connection pool, a rate limit, the AI
   provider) and fix only that, then test again.
8. **Every AI part has a cost per request, a monthly budget and hard caps** before it is built (section 2), and a
   written answer to the three distributions: where the work runs, where the data lives, where the risk sits.

## 1. Nine claims and what load tests showed

From the video "Myths and realities of system design" (Bug & Fix, https://youtu.be/XkOM6jc1OyM). Numbers as shown on
its slides; not repeated by this skill. Use them as a reason to measure, not as a promise for your app.

| Claim | What the tests showed | Do this |
|---|---|---|
| Pick the fastest language | $12 box (1 vCPU, 2 GB, Postgres on the same box), Twitter-style app, users held under 0.5 s: Rust 6,900, Go 6,500, Bun 4,200, Node 3,250, Laravel 750. Rust vs Go is a tie; the database became the bottleneck | No rewrite for speed; measure first |
| The framework does not matter | Plain PHP held 2,700 users, Laravel 750 (≈9 ms of setup on every request). The fastest was not the steadiest: 95 of 100 requests within 26 ms on Node + Fastify, 445 ms on Bun's built-in server | Check what the framework does on every request |
| Use a "real" database | Mostly reads: SQLite 13,400, MariaDB 9,300, MySQL 6,650, Postgres 6,350. Write-heavy: SQLite fell to 1,550 (last) once it had to save every write to disk like the others; it lets one writer in at a time | Mostly reads: SQLite is fine. Heavy writes: Postgres or MariaDB. Index what queries filter or sort on |
| A small server runs out of memory or disk | On the $12 box the CPU hit 99% first; not RAM, database or disk | Watch CPU first |
| Add a cache | Roughly double the users on the same box: 2,500 no cache, 4,000 cache in the app (1 s), 5,250 cache in Nginx. Price: stale data, harder debugging | Cache close to the user, only data that may be a little old |
| More servers are faster | Same cores and price: one 64-CPU box and 32 small boxes behind a light load balancer tie (38,650 req/s); a heavier load balancer ≈ ¼ less. Resizing one live big server: 34.7 s down; one big box dying: 100% failed; small boxes: 0 failed | Bigger is never cheaper; more small servers buy uptime |
| Microservices scale better | Same money: monolith on one box 60,000, monolith on 4 small boxes 50,000, best microservices setup 30,000; 2.6× the CPU per request (every hop packs and unpacks a message) | Start with one program; split when teams must ship and fail on their own |
| Shard the database | Even at 70% writes: one big database 59,000, 3 shards 43,000. Shards only won after the big one was cut to 8 GB RAM and a slow disk | Shard last; more databases buy uptime, not speed |
| Serverless is cheaper | Quiet month with four 10-minute sales: $17.75 on Lambda + DynamoDB. Normal busy day: $989 on Lambda vs $211 for one 8-CPU server | Steady traffic: a server. Tiny or spiky traffic: serverless |

The video's own summary: language and framework decide how much one box can do; splitting things up buys uptime, not
speed. One server goes further than most people think (public leaderboards in the video: 722,000 on 16 CPUs with
normal frameworks; 1,385,000 connected users with Rust on 2 cores).

## 2. AI parts: cost, budget and the three distributions

An AI call costs money on every request, so an AI app can pass the crowd test and still fail on the bill. Work these
out before building, and write them next to the design.

| Step | How |
|---|---|
| Cost per request | tokens in × price in + tokens out × price out. Prices from the provider's own price page on the day; tokens from one real request (the API's `usage` field) |
| Per month | cost per request × requests per user per day × users × 30, at normal and at busy use: `python scripts/crowd_test.py --cost` prints it |
| Budget | one monthly amount per product; the busy-use cost must fit |
| Hard caps | the provider's spend limit if it offers one, plus your own daily cap per user and per app in code. When a cap is hit the user gets a clear message (section 4) |
| Cheaper first | the cheapest model that passes your test set; cache repeated answers; shorter prompts and shorter answers |
| Over budget | cheaper model → cache → shorter prompt → tighter limits, one step at a time, measured each time |

**The three distributions.** For each AI part, answer three questions:

| Spread | Question | Good default |
|---|---|---|
| Work | What is plain code and what really needs AI? Where does each step run: the user's device, your server, a cloud AI? | Code for every fixed rule; a small or on-device model first; a big cloud model only for what the small one fails |
| Data | Where does each kind of data live, who keeps copies, and what does the AI provider see? | Personal data stays where it is needed; the AI gets only what the request needs; backups are named and tested |
| Risk | Which single failure takes everything down, and what limits the damage? | A fallback model or provider, timeouts, AI suggests and code acts for anything risky, update one group first, spend caps |

## 3. Crowd test

`scripts/crowd_test.py` is plain Python 3.8+ (standard library only). A stage starts N users; each sends a request,
waits for the answer, sends the next, until the stage ends. Default: 1 → 10 → 50 users, 20 s each, 3 runs.

| What | Command |
|---|---|
| A page or API, no AI | `python scripts/crowd_test.py http://127.0.0.1:8000/health` |
| Several paths (users take turns) | `python scripts/crowd_test.py http://127.0.0.1:8000/ http://127.0.0.1:8000/api/items` |
| POST a JSON body | `python scripts/crowd_test.py http://127.0.0.1:8000/api/chat --post body.json` |
| Your own staging host | `python scripts/crowd_test.py https://staging.example.com/health --allow-host staging.example.com` |
| Quick look | `--stages 1,10 --secs 10 --runs 1` |

**AI features: fake model first.** `python scripts/crowd_test.py --fake-ai 8099` starts a local model that answers
like the OpenAI Chat Completions API (`/v1/chat/completions`, also used by OpenRouter, Ollama and others) and the
Anthropic Messages API (`/v1/messages`), plain or streaming, after `--fake-delay` seconds (default 0.8). Point the
app at it with any key, for example `OPENAI_BASE_URL=http://127.0.0.1:8099/v1` or
`ANTHROPIC_BASE_URL=http://127.0.0.1:8099`, or the app's own base-URL setting. If the app has no such setting, add one
(an environment variable) before testing.

**PASS** (last stage, middle run): p95 ≤ 1 s (`--p95`), p95 at most 2× the first stage's p95 (`--growth`, so distance
to the server does not count, only slowing down under the crowd), errors ≤ 1% (`--errors 0.01`). Exit code 0 = PASS,
1 = FAIL, 2 = refused. Pick the stages from real numbers: expected users at the same time at the busiest minute, ×2.

Skip static pages served by a CDN; the CDN carries them. Test the parts your own server runs.

## 4. Pull-the-plug test

On a local or test copy. Switch off one thing at a time and check three things: **the user sees a clear message,
nothing is lost, and it comes back by itself** when the part is back.

| Part | How to pull the plug | Good result |
|---|---|---|
| AI provider | Wrong key; `--fake-status 429` (rate limit) or `500`; `--fake-delay 60` (hangs) | "Busy, try again" within a set timeout; no endless spinner; no crash |
| Database | Wrong address or stop it | Clear error page; nothing half-saved; reconnects when back |
| Server asleep or restarting | Stop and start it (free hosts sleep) | Front end shows a waiting message and retries |
| Internet (offline apps, devices) | Airplane mode or unplug | Local features keep working; sync later |
| Message broker or job queue | Stop it | Clients reconnect; no lost jobs |
| Login, payment or email service | Point it at a wrong address | Clear message; the user can try again; no double charge |
| One of many servers | Stop one | Others keep serving |

## 5. Write it down

One row per run in the project's test log (for example `test-log.md`): date · part · test (crowd / plug / speed) ·
machine · result (p95, errors, or what happened) · first limit hit · next step. A design decision that follows from
a test names the run it came from.

## Output Artifacts

- Crowd-test result per stage: p50/p95, error rate, PASS/FAIL against the thresholds, exit code 0/1/2.
- The first limit hit (CPU, database, memory, connection pool, rate limit, AI provider) and the one next step.
- A pull-the-plug table: per part, what the user saw, whether anything was lost, whether it recovered by itself.
- An AI cost sheet: cost per request, per user per month, at normal and busy use, against the monthly budget, with the caps.
- One test-log row per run: date, part, test, machine, result, first limit, next step.

## Anti-Patterns

- **Load-testing a host you do not own or run.** The script allows localhost only unless you name your own host with `--allow-host`; never point it at someone else's service.
- **Calling a paid AI model during a load test.** Use `--fake-ai`; a crowd test against a real model is a bill, not a test.
- **Pulling the plug on live user data.** Use a local or staging copy.
- **Trusting one run.** Identical runs differ by about ±10%; report the middle of 3 with the spread.
- **Scaling before measuring.** A rewrite in a "faster" language or a split into services without a failing crowd test usually lowers what one box can do.
- **Guessing AI prices.** Read them from the provider's own price page on the day, and set a hard spend cap before launch.
- **Pushing a small or free server over.** The script caps a stage at 100 users and 60 s.

## Cross-References

- `engineering-team/skills/senior-qa` — for the wider test plan once load and failure tests pass.
- `engineering-team/skills/senior-devops` — for monitoring, deploys and rollbacks after a crowd test names the limit.
- `engineering-team/skills/senior-architect` — for the design decision a failing test points to (cache, bigger box, more servers, split).
- `engineering-team/skills/tech-stack-evaluator` — for cost and migration analysis before a language or platform switch.
- `engineering-team/skills/incident-commander` — for when the pull-the-plug test turns into a real outage.
