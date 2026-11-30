<!--
  ILLUSTRATIVE EXPECTED OUTPUT (SYNTHETIC FORMAT EXAMPLE)
  Inputs: examples/before-chat-polluted.md + examples/source-chat-excerpt.md
  Intended Reader: Backend engineers familiar with HTTP and rate limiting, with zero chat history.
  Intended Task: Understand the architecture choice and rate-limiting rules, and verify post-deploy HTTP 429 response requirements.
  Note: This file illustrates expected document structure and external checklist format — it is NOT a recorded live execution log.
  For actual execution verification records, see docs/verification-matrix.md.
-->

# Checkout Edge Rate-Limiting: Architecture Decision & Policy

## Scope and Rationale

Checkout API throttling is moving from a centralized Envoy leaky-bucket limiter to **edge token-bucket middleware backed by regional Redis counters**.

- **Why not centralized Envoy?** Under peak traffic, centralized leaky-bucket throttling adds ~14 ms p99 latency and creates a single bottleneck during regional failovers.
- **Why edge token-bucket?** It keeps added p99 latency under 4 ms and isolates traffic spikes by region.

## Enforcement Rules

- **Standard limits**: Each API tenant is capped at a sustained rate of **120 requests/minute** with a burst ceiling of **240 requests**.
- **Quiet Window exception (daily 02:00–02:05 UTC)**: During the daily settlement batch window, burst caps double to **480 requests** so scheduled batch retries do not trigger false throttling.
- **Post-deploy response requirement**: Throttled requests must return HTTP `429` accompanied by a valid `Retry-After` header.

## Scope Boundaries

This note covers architecture rationale, rate-limiting enforcement rules, and post-deploy HTTP `429` response criteria. Deployment procedures, regional Redis provisioning, and rollback scripts are outside the scope of this policy note.

---

### Illustrative External Delivery Notes (Format Example — Emitted Outside Document Body)

> *Note: The fields below illustrate the expected structure of the external 5-item checklist for a `Standard` tier run with polish enabled. Actual delivery status and reader details must always reflect what your host actually executed and verified.*

- **Delivery Status (Illustrative)**: `Independently Reviewed` *(falls back to `Self-Checked, Pending Independent Review` + Minimal Review Kit with self-check questions if your host cannot verify an isolated blind reader)*
- **Execution Tier**: `Standard` | **Polish & Reshape Mode**: `2) Polish Only` *(Plain-Spoken + De-AI + Anti-Defensive; original section order locked)*
- **Verifiable Revision Checklist**:
  1. **Contamination cleaned**:
     - Removed chat opener (*"Great point — I've updated this note per our discussion above..."*), old-draft reference (*"our old table of mistakes..."*), and chatbot sign-off (*"Let me know if you'd like..."*).
     - **Removed orphaned symbol**: stripped vestigial symbol `$\beta_0$` (introduced once inline, never referenced again, confirmed dropped in Round 2 source log) while preserving the plain-language rate `120 requests/minute`.
     - **Removed sourceless peripheral reference (backfill reminder)**: removed dangling citation to unattached file `draft_notes_v2.md` (Lua fallback rationale). Backfill a brief rationale directly into this document if readers need it.
  2. **Context expanded & style polished**:
     - Replaced chat codenames (`Option B`, `Route R`) with explicit architecture descriptions grounded in Round 1.
     - Defined cross-material carry-over term **Quiet Window** (daily 02:00–02:05 UTC settlement batch, burst cap doubled to 480 requests) from Round 2.
     - Removed clustered AI clichés (*"isn't just X — marks a pivotal milestone"*, *"robust, seamless, scalable resilience paradigm"*, *"empowers"*).
  3. **Blind reader verification**: *(In a live run, report the actual reader model tier, round count, isolation/transcript audit result, prompt-truncation check, and split verdict `Fidelity checked | Comprehension checked | Visual & static export checked` — or attach the Minimal Review Kit with 3–4 answer-free questions if isolation could not be confirmed.)*
  4. **Optional suggestions (non-blocking)**: Link to the companion deployment/rollback runbook once published so readers know where operational procedures live.
  5. **Coverage boundaries**: Source excerpt covers architecture choice, Quiet Window definition, and HTTP `429` response criteria; exact rollout dates and owners were not supplied in source materials.
