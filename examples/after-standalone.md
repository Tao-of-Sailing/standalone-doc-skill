# Checkout Edge Rate-Limiting Migration Plan

## Scope and Rationale

We are migrating checkout API rate limiting from a centralized Envoy leaky-bucket limiter to **edge token-bucket middleware backed by regional Redis counters**.

- **Why not centralized Envoy?** Under peak traffic, centralized leaky-bucket throttling adds ~14 ms p99 latency and creates a single regional failover bottleneck.
- **Why edge token-bucket?** It keeps added p99 latency under 4 ms and isolates traffic spikes by region.

## Enforcement Rules

- **Standard limits**: Each API tenant is capped at a sustained rate of **120 requests/minute** with a burst ceiling of **240 requests**.
- **Quiet Window exception (daily 02:00–02:05 UTC)**: During the daily settlement batch window, burst caps double to **480 requests** so scheduled batch retries do not trigger false throttling.
- **Verification criterion**: After deployment, throttled requests must return HTTP `429` accompanied by a valid `Retry-After` header.

## Scope Limitations

This plan covers rate-limiting enforcement rules and post-deploy verification only; it does not cover regional Redis provisioning or rollback scripts.

---

<!-- Everything below illustrates the external delivery checklist output OUTSIDE the delivered document body. -->

### Example Delivery Notes (Emitted Outside Document Body)

- **Delivery Status**: `Independently Reviewed`
- **Execution Tier**: `Standard` | **Expression Polish**: `Enabled (Plain-Spoken + De-AI)`
- **Verifiable Revision Checklist**:
  1. **Contamination cleaned**:
     - Removed chat opener (*"Great point — I've updated this memo per our discussion above..."*), old-draft apology (*"our old table of mistakes..."*), and chatbot sign-off (*"Let me know if you'd like..."*).
     - **Removed orphaned symbol**: stripped vestigial symbol `β₀` (introduced once in Rollout Policy, unused elsewhere, confirmed dropped in Round 2 source log) while preserving the plain-language rate `120 requests/minute`.
     - **Removed sourceless peripheral reference (backfill reminder)**: removed dangling citation to unattached file `draft_notes_v2.md` (Lua fallback rationale). If readers need the Lua fallback rationale, backfill a short summary directly into this doc.
  2. **Context expanded & style polished**:
     - Replaced chat codenames (`Option B`, `Route R`) with explicit architecture descriptions grounded in Round 1.
     - Defined cross-material carry-over term **Quiet Window** (daily 02:00–02:05 UTC settlement batch, burst cap doubled to 480 requests) from Round 2.
     - Removed clustered AI clichés (*"isn't just X — marks a pivotal milestone"*, *"robust, seamless, scalable resilience paradigm"*, *"empowers"*).
  3. **Blind reader verification**: `Standard` tier (`flash` reader), 1 round, isolated context verified (0 unauthorized file/search calls, no prompt truncation); all core Q&A grounded in text with 0 blocking gaps.
  4. **Optional suggestions (non-blocking)**: Consider adding concrete Redis failover behavior and rollback steps if this memo will later serve as an on-call runbook.
  5. **Coverage boundaries**: Source excerpt covers architecture choice, Quiet Window definition, and verification criterion; exact rollout dates and owner names were not provided in source materials.
