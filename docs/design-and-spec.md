# Architecture, Design Rationale & Specification

This document explains the methodology and safety invariants behind `standalone-doc-skill` (`v0.5.0`). Runtime execution requires only [SKILL.md](../SKILL.md) (and [references/humanize-plain-style.md](../references/humanize-plain-style.md) when optional polish is enabled); agents do not need to read this file during normal runs.

## 1. The Problem: Context Pollution

When you co-write a report, design doc, or paper draft over 10–30 turns of AI chat, the final draft often *reads smoothly to you* because your brain fills in everything you discussed earlier. To a stranger who never saw the chat, the same document is full of hidden traps:

- **Conversational wrappers**: *"Great point"*, *"Updated per our discussion"*, *"Let me know if you want slides"*.
- **Undefined chat codenames**: *"Option B"*, *"Route R"*, *"the table we fixed last round"*.
- **Cross-material carry-over terms**: internal labels or definitions inherited from an earlier document that the reader never received.
- **Orphaned symbols & vestigial notations**: math symbols or numbered tags introduced once inline from an abandoned draft section and never referenced again (or colliding with later notation).
- **AI writing clichés**: clustered filler (*"not just X — marks a pivotal milestone"*, buzzword triplets, hollow wrap-ups).

Standard "polish this" prompts fix surface phrasing while leaving structural blind spots untouched — or worse, hallucinate plausible-sounding explanations to paper over missing sources.

## 2. Core Design Pillars

### Step 0: Hard-Stop Confirmation Gate
Earlier versions placed *"read the full draft"* before checking intake inputs. Real blind tests across multiple hosts exposed two failure modes:
1. Single-turn chat models read the draft, inferred defaults from inline hints, and skipped asking completely.
2. Agentic hosts spent 20+ steps reading long PDFs before asking, then lost the questions when delegating to an optional UI widget.

`v0.5.0` moves the 4-input check (`Target Reader Profile`, `Reading Purpose`, `Execution Tier`, `Expression Polish`) into **Step 0** before full-draft reading, allows at most a light skim of title/opening/TOC on external files, forbids silent defaults, and requires every missing question to appear verbatim in visible reply text.

### Progressive Disclosure
- [SKILL.md](../SKILL.md) (~120 lines) loads on activation.
- [references/humanize-plain-style.md](../references/humanize-plain-style.md) (~50 lines) loads **only** when the user explicitly opts into optional expression polish, keeping default token overhead minimal and preventing unwanted style rewrites.

### Three Execution Tiers

| Tier | Best For | Reference Reading Strategy | Blind Reader Strategy | Highest Reachable Status |
| --- | --- | --- | --- | --- |
| **Fast** | Quick memos, internal syncs, rapid cleanup | Draft + final iteration round; targeted search for missing terms | Skipped; outputs minimal review kit outside the body | `Self-Checked, Pending Independent Review` |
| **Standard** *(Recommended)* | Most engineering specs, reports, proposals | Final round baseline + targeted lookup in earlier rounds on demand | Default 1 round (prefers faster/lighter model like `flash` when supported); Round 2 only after fixing source-backed blockers | `Independently Reviewed` |
| **Deep** | Long technical theories, external publications, high-stakes docs | Full read of all reference rounds/materials | 1–2 rounds with peer high-reasoning model | `Independently Reviewed` |

### Context-Isolated Blind Reader & Anti-Truncation
A self-review by the same agent that just read your 5,000-line chat log cannot detect invisible assumptions. Step 4 spawns a **fresh, zero-history reader** given only three inputs: candidate body (or single snapshot file path), target reader profile, and reading task.

Two hard-won engineering invariants govern Step 4:
1. **Hard Isolation or Soft Isolation + Behavioral Verification**: When a host cannot disable read-only tools on subagents, the main agent forbids unauthorized file/search calls and audits the subagent's execution transcript afterward (`0` unauthorized reads/searches, no prompt truncation, no contaminating workspace rules).
2. **Instructions Before Payload + Snapshot Fallback**: On ~48 KB documents, inline subagent prompts can hit host length caps (~24k chars) and silently truncate trailing instructions. Placing all 4 review instructions *before* `{candidate_body_or_snapshot_path}` and switching to a single-path snapshot file above ~20,000 characters eliminates silent cutoff.

### Non-Downgrade & Round-2 Freeze Guardrails
- **Operational tasks never downgrade**: Missing executable steps or verification criteria in deployment/config/migration docs are always **blocking gaps** — never narrowed away or demoted to optional suggestions.
- **Open research questions never over-interrupt**: Unresolved future-work or formalization questions inherent to a conceptual framework belong in **Optional Suggestions**, never triggering extra user Q&A pauses.
- **Round-2 freeze**: After Round 2 clears all blocking gaps, minor non-blocking wording/diagram tweaks are recorded in the external checklist rather than edited into the body without remaining review budget.

## 3. Delivery States

| Status | Meaning |
| --- | --- |
| **Independently Reviewed** | Fresh blind reader completed; hard isolation or soft isolation + behavioral/truncation verification confirmed; key answers grounded in text; zero unresolved blocking gaps or conflicts; delivered body is the exact reviewed text. |
| **Self-Checked, Pending Independent Review** | Self-checked, but `Fast` tier was chosen, isolated reader was unavailable (e.g., plain chat UI), isolation/truncation could not be verified, or post-review edits were made. |
| **Draft with Blocking Gaps** | Unresolved blocking gaps or source conflicts await author input, or blocking issues persisted after 2 rounds. |

## 4. Inspirations & Credits

All rules in `standalone-doc-skill` were written independently from scratch while drawing methodological inspiration from:

- [Anthropic `doc-coauthoring`](https://github.com/anthropics/skills/blob/main/skills/doc-coauthoring/SKILL.md) — independent context-isolated reader verification pattern.
- [`blader/humanizer`](https://github.com/blader/humanizer/blob/main/SKILL.md) — cluster-based AI-writing cliché detection grounded in Wikipedia's Signs of AI Writing.
- [`ELI5`](https://github.com/DreambigOu/ELI5/blob/main/skills/eli5/SKILL.md) — explicit audience calibration (adapted without forcing oversimplified analogies on experts).
- [`writing-skills`](https://github.com/benjaminjackson/writing-skills/blob/main/documentation/skills/write/SKILL.md#3-what-never-gets-written) — dedicated conversational-residue cleanup principles.
- [Agent Skills Specification](https://agentskills.io/) — portable `SKILL.md` + `references/` progressive-disclosure layout.
