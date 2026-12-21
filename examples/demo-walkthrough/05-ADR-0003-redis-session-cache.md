# ADR-0003: Shared Redis session cache for API replicas

- **Status:** ratified
- **Date:** 2026-07-03
- **Tags:** `platform`, `reliability`, `architecture`
- **Supersedes:** ADR-0001-in-process-session-cache.md

## Context

ADR-0001 assumed a single API instance. Multi-replica deploys broke session consistency with in-process cache.

## Decision

Use managed Redis for session flags across API replicas. Client timeout 50ms; on timeout or error, degrade to uncached path (no silent wrong reads). Key prefix: `{service}:session:`.

## Consequences

### Positive

- Consistent session flags after deploys and across replicas.
- Reuses existing Redis operational playbooks.

### Negative / risks

- Network hop and Redis availability become session dependencies.
- Key explosion if namespaces are not disciplined.

### Follow-ups

- Document failover runbook in infra README.
- Add integration test for Redis-down degraded mode.
