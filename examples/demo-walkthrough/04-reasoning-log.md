# Reasoning log: Replace in-process cache with Redis

- **Task ID / link:** DEMO-REDIS-01
- **Owner(s):** Alex
- **Date started:** 2026-07-03
- **Tags:** `platform`, `reliability`, `reasoning-log`
- **Sources:** inbox stub `auto-20260703-redis.md`, `local/chat-log/2026-07-03.md`

## Context

Single-node cache caused sticky sessions and stale reads after deploys. API runs multiple replicas; session flags must be shared.

## Thought stream

- 2026-07-03 — Considered Memcached vs Redis; ops already runs Redis for queues.
- 2026-07-03 — Worried about latency vs in-memory; need bounded timeouts and circuit breaker.
- 2026-07-03 — **Dead end:** “Just use DB” — load on hot path too high; rejected for v1.

## Options considered

| Option | Pros | Cons | Verdict |
|--------|------|------|---------|
| Redis (managed) | Existing skill, TTL support | Cost, network hop | **Chosen** |
| Memcached | Simple | Second system, no structure | Rejected |
| In-process only | Fast | Wrong for multi-replica | Rejected |

## Outcome

Implement Redis with 50ms timeout, fallback to “no cache” (degraded, not wrong). Keys prefixed by service name.

## Artifacts

- ADR: `decisions/ADR-0003-redis-session-cache.md`
- PRs: PR 441
