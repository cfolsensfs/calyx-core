# Inbox stub (auto-generated after commit)

- **Commit:** `a1b2c3d` — feat(api): add Redis session cache with timeout fallback
- **Date:** 2026-07-03
- **Files touched:** `apps/api/src/cache/redis-session.ts`, `apps/api/src/middleware/session.ts`

## Subject

feat(api): add Redis session cache with timeout fallback

## Stats

- 4 files changed, 187 insertions(+), 12 deletions(-)

## Distill prompt

Use `.calyx/core/prompts/distill-inbox-stub-onepager.txt` with recent `local/chat-log/` and this stub.

## Open questions

- Failover if Redis partition?
- Key namespace per tenant?
