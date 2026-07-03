# local/chat-log/2026-07-03.md (gitignored — fixture excerpt)

## Turn — user
We're on multiple API replicas now. In-process session cache is wrong after deploys. Redis vs Memcached?

## Turn — assistant
Ops already runs Redis for queues. Memcached is a second system. DB on the hot path is a dead end for v1 — load too high. Recommend Redis with 50ms timeout and circuit breaker; degrade to no-cache rather than wrong reads.

## Turn — user
OK — document options and ship with prefixed keys per service.
