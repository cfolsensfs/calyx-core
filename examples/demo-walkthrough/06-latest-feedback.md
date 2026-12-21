# Calyx feedback loop — latest (fixture)

- **Mode:** guided
- **Class:** architecture_binding
- **Confidence:** high
- **Should fail (guardrail):** false — evidence present in guided mode

## Change summary

Touches `apps/api/src/cache/redis-session.ts`, `apps/api/src/middleware/session.ts` — session boundary and shared cache.

## Evidence policy

| Required | Status |
|----------|--------|
| Reasoning log | ✓ `04-reasoning-log.md` |
| ADR | ✓ `05-ADR-0003-redis-session-cache.md` |

## Remediation (if missing)

Link reasoning log and ratified ADR in PR description, or add override:

`[calyx-override:hotfix prod outage|owner:alex|expires:2026-07-10]`

## Suggested commands

```bash
bash .calyx/core/tooling/calyx-feedback-loop.sh --mode guided
```
