# Architecture, Design Rationale & Specification

This document explains the methodology, design trade-offs, and evidence boundaries behind `standalone-doc-skill` (`v0.5.0`). Runtime execution requires only [SKILL.md](../SKILL.md) (and [references/humanize-plain-style.md](../references/humanize-plain-style.md) when optional polish is enabled); agents do not need to load this file during normal runs.

## 1. The Problem: Context Pollution

When you co-write a report, design doc, or paper draft over 10–30 turns of AI chat, the final draft often *reads smoothly to you* because your brain supplies everything discussed earlier. To a reader who never saw the chat, the same document contains structural blind spots:

- **Undefined chat codenames**: *"Option B"*, *"Route R"*, *"the table we fixed last round"*.
- **Cross-material carry-over terms**: internal labels or definitions inherited from an earlier document that the reader never received.
- **Unattached private references & orphaned symbols**: citations to missing files (`draft_notes_v2.md`) or math/numbering symbols introduced once inline from an abandoned draft section and never referenced again.
- **Conversational wrappers & AI clichés**: *"Great point"*, *"Updated per our discussion"*, clustered filler (*"not just X — marks a pivotal milestone"*), and chatbot sign-offs.

Standard "polish this" prompts address surface phrasing while leaving missing context untouched — or tempting the model to invent plausible explanations when sources are absent.

## 2. Core Design Pillars

### Step 0: Hard-Stop Confirmation Gate
Earlier versions placed *"read the full draft"* before checking intake inputs. Maintainer tests across hosts revealed two failure modes:
1. Single-turn chat models read the draft, inferred defaults from inline labels, and skipped asking completely.
2. Agentic hosts spent 20+ steps reading long PDFs before asking, then dropped the questions when attempting to hand them off to an optional UI widget.

`v0.5.0` moves the 4-input check (`Target Reader Profile`, `Reading Purpose`, `Execution Tier`, `Expression Polish`) into **Step 0** before full-draft reading, limits external file inspection to at most a light skim of title/opening/TOC, forbids silent default substitution, and requires every missing question to appear verbatim in visible reply text. When all 4 inputs are supplied upfront (as in the Quickstart), Step 0 passes immediately without extra turns.

### Progressive Disclosure
- [SKILL.md](../SKILL.md) (~130 lines, ~20.5k chars) loads on activation.
- [references/humanize-plain-style.md](../references/humanize-plain-style.md) (~45 lines) loads **only** when the user explicitly opts into optional expression polish, keeping default overhead lower and avoiding unintended style rewrites.

### Three Execution Tiers

| Tier | Best For | Reference Reading Strategy | Blind Reader Strategy | Highest Reachable Status |
| --- | --- | --- | --- | --- |
| **Fast** | Quick memos, internal syncs, rapid cleanup | Draft + final iteration round; targeted search for missing terms | Skipped; outputs Minimal Review Kit outside the body | `Self-Checked, Pending Independent Review` |
| **Standard** *(Recommended)* | Most engineering specs, reports, proposals | Final round baseline + targeted lookup in earlier rounds on demand | Default 1 round (prefers faster/lighter model when supported); Round 2 only after fixing source-backed blockers | `Independently Reviewed` |
| **Deep** | Long technical theories, external publications, high-stakes docs | Full read of all reference rounds/materials | 1–2 rounds with peer high-reasoning model | `Independently Reviewed` |

### Context-Isolated Blind Reader & Anti-Truncation Strategy
A self-review by the same agent that just read a multi-thousand-line chat log shares the author's blind spots. Step 4 adapts the independent-reader pattern (pioneered in Anthropic's `doc-coauthoring`) into a **fresh, zero-history reader** receiving only three inputs: candidate body (or single snapshot file path), target reader profile, and reading task.

Two practical safeguards govern Step 4:
1. **Hard Isolation or Soft Isolation + Behavioral Verification**: When a host cannot disable read-only tools on subagents, the main agent forbids unauthorized file/search calls and inspects the subagent's execution transcript afterward (`0` unauthorized reads/searches, no prompt truncation, no contaminating workspace rules). If neither can be confirmed, the run must fall back to `Self-Checked, Pending Independent Review` + Minimal Review Kit.
2. **Instructions Before Payload + Snapshot Heuristic**: On ~48 KB manuscripts in Antigravity testing, inline subagent prompts hit a ~24,000-character cap and silently clipped trailing instructions. Placing all 4 review instructions *before* `{candidate_body_or_snapshot_path}` and recommending a single-path snapshot file above ~20,000 characters mitigates tail truncation. *(The ~20,000-character threshold is a defensive heuristic, not a universal host guarantee; actual limits vary by host, and runs that cannot confirm complete reading must honestly downgrade.)*

### Strict Rules vs. Model Guarantees
- **No-fabrication rule**: `SKILL.md` enforces a binding rule forbidding invented facts, citations, or operational steps — this is a strict authoring constraint and audit standard, not a guarantee that an LLM can never make a mistake.
- **Operational tasks never downgrade**: Missing executable steps or verification criteria in deployment, configuration, or migration docs are locked as **blocking gaps** — never narrowed away or demoted to optional suggestions (see [examples/blocking-migration-test.md](../examples/blocking-migration-test.md)).
- **Open research questions never over-interrupt**: Unresolved future-work or formalization questions inherent to a conceptual framework belong in **Optional Suggestions**, never triggering extra user Q&A pauses.
- **Round-2 freeze**: After Round 2 clears all blocking gaps, minor non-blocking wording/diagram tweaks are recorded in the external checklist rather than edited into the body without remaining review budget.

## 3. Delivery States & Scope Boundaries

| Status | What It Certifies (and Does Not Certify) |
| --- | --- |
| **Independently Reviewed** | Fresh blind reader completed; hard isolation or soft isolation + behavioral/truncation verification confirmed; key answers grounded in text; zero unresolved blocking gaps or source conflicts; delivered body is the exact reviewed version. *Certifies scoped comprehension & consistency review only — does not guarantee absolute factual, academic, or production correctness.* |
| **Self-Checked, Pending Independent Review** | Main-agent self-check completed, but `Fast` tier was selected, isolated reader was unavailable (e.g., plain web chat), isolation/truncation could not be verified, or post-review edits were made without re-review. |
| **Draft with Blocking Gaps** | Unresolved blocking gaps or source conflicts await author input, or blocking issues persisted after 2 blind-reader rounds. |

## 4. Inspirations & Prior Art

All rules in `standalone-doc-skill` were written independently while drawing methodological inspiration from existing open work (none of these techniques are claimed as first-invented here):

- [Anthropic `doc-coauthoring`](https://github.com/anthropics/skills/blob/main/skills/doc-coauthoring/SKILL.md) — independent context-isolated reader verification pattern.
- [`blader/humanizer`](https://github.com/blader/humanizer/blob/main/SKILL.md) — cluster-based AI-writing cliché detection grounded in Wikipedia's Signs of AI Writing.
- [`ELI5`](https://github.com/DreambigOu/ELI5/blob/main/skills/eli5/SKILL.md) — explicit audience calibration (adapted without forcing oversimplified analogies on specialists).
- [`writing-skills`](https://github.com/benjaminjackson/writing-skills/blob/main/documentation/skills/write/SKILL.md#3-what-never-gets-written) — dedicated conversational-residue cleanup principles.
- [Agent Skills Specification](https://agentskills.io/) — portable `SKILL.md` + `references/` progressive-disclosure layout.
