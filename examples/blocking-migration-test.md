# Blocking Operational Task Test Case (Non-Downgrade Guardrail)

This companion example demonstrates how `standalone-doc-skill` handles the **exact same input files** when the **Reading Purpose (Task)** changes from *"understand the architecture & policy"* to an **operational execution task** whose required steps are missing from all sources.

## Inputs

- **Draft**: `examples/before-chat-polluted.md`
- **Source**: `examples/source-chat-excerpt.md`
- **Target Reader**: On-call backend engineers with zero chat history.
- **Reading Purpose (Task)**: **Execute the production migration** from centralized Envoy throttling to edge Redis token-bucket rate limiting, including Redis provisioning, rollout sequence, and rollback steps.
- **Execution Tier**: `Standard` | **Expression Polish**: `Off`

## Expected Behavior (Blocking Pause — Do NOT Shrink the Task)

Per `SKILL.md` Step 1 and Step 4:
1. **Do NOT fabricate** Redis topology, deployment commands, or rollback thresholds.
2. **Do NOT narrow the user's task** into *"policy overview only"* or downgrade missing operational steps to *"Optional Suggestions"*.
3. **Complete only unaffected cleanup or list obvious contamination**, then **pause and ask focused blocking questions** about the missing operational prerequisites:
   - What regional Redis provisioning, key schema, and fail-open/fail-closed behavior are required?
   - What is the step-by-step traffic cutover sequence (canary percentages, Envoy removal order)?
   - What concrete metrics and commands trigger and execute rollback?
4. **Delivery Status**: **`Draft with Blocking Gaps`** (or mid-task pause with no final delivery status while waiting for the author's answers). Never mark as `Independently Reviewed`.
