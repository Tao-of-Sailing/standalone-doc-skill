# Cross-Platform Verification Matrix & Acceptance Test Guide

We strictly separate three evidence tiers so readers never confuse static spec compatibility with live execution:
- **Publicly Verifiable Run**: executed on public synthetic examples in this repository with recorded inputs, host/model, and observed behavior below.
- **Maintainer Self-Tested (Private Corpus)**: tested end-to-end by the maintainer on private multi-turn drafts; no public transcript attached.
- **Spec-Compatible (Untested)**: follows the host's documented skill layout (`SKILL.md` + `references/`), not yet directly run end-to-end by the maintainer.

## 1. Host & Distribution Compatibility Matrix

| Host / Tool | Evidence Tier | Install Location | Trigger Method | Blind Reader Isolation & Fallback | Last Verified / Notes |
| --- | --- | --- | --- | --- | --- |
| **Antigravity** | **Maintainer Self-Tested** + **Publicly Verifiable Run** *(see §4)* | `.agents/skills/standalone-doc-skill/` | Natural language or explicit skill mention | Soft Isolation + Behavioral Verification (subagent transcript audit: 0 unauthorized reads, 0 truncation); falls back to Minimal Review Kit if unverified | 2026-11-28 (macOS, Gemini high-reasoning main + `flash` blind reader; Chinese `v0.5.0` private 14-page PDF & English `v0.5.0` synthetic suite below) |
| **Codex (CLI / IDE)** | **Maintainer Self-Tested** | `.agents/skills/standalone-doc-skill/` | `$standalone-doc-skill` or natural language | Depends on local subagent configuration; honestly degrades to Minimal Review Kit (`Self-Checked`) when clean isolation is unavailable | 2026-11-27 (macOS; verified auto-discovery, Step-0 hard stop, and full workflow on Chinese `v0.5.0`) |
| **Skills CLI (`npx skills`)** | **Publicly Verifiable Run** | `./.agents/skills/standalone-doc-skill/` (project) or global `-g` | Distribution installer only (Node.js `>= 22.20.0`) | N/A (installs `SKILL.md`, `references/`, and `examples/`) | 2026-11-28 (`skills` v1.9.1 on Node v26.13.1; verified `--list`, `add`, `list`, `update`, `remove` in clean `/tmp` project) |
| **ChatGPT Web (Plain / Projects / Custom GPT)** | **Maintainer Self-Tested (Intake & Limits)** | Upload `SKILL.md` as Project/Knowledge file or chat attachment *(exceeds 8,000-char instruction cap)* | Short instruction pointing to attached `SKILL.md` | No isolated subagents → degrades to Minimal Review Kit (`Self-Checked, Pending Independent Review`) | 2026-11-28 (verified 8,000-char instruction limit & Step-0 gate motivation; full English `v0.5.0` re-test pending) |
| **Claude Web (Plain / Projects)** | **Spec-Compatible (Untested)** | Upload `SKILL.md` to Project Knowledge or attach in chat | Short instruction pointing to attached `SKILL.md` | No isolated subagents → Minimal Review Kit fallback | Untested directly by maintainer |
| **Claude Code** | **Spec-Compatible (Untested)** | `~/.claude/skills/standalone-doc-skill/` or project `.claude/skills/` | Natural language or slash/skill discovery | Supports clean subagents; isolation verification depends on tool permissions | Untested directly by maintainer; community reports welcome |
| **Cursor / Gemini CLI / OpenCode** | **Spec-Compatible (Untested)** | `.agents/skills/standalone-doc-skill/` (or host equivalent) | Natural language | Depends on runtime subagent support; degrades to Minimal Review Kit | Untested directly by maintainer; community reports welcome |
| **Release `.skill` Archive** | **Static Bundle Verified** | Unzip into `.agents/skills/` or host bundle importer | Same as target host | Bundles `SKILL.md` + `references/` only (excludes `examples/`) | 2026-11-28 (ZIP structure & byte-for-byte round-trip verified; direct one-click import varies by host) |

## 2. Operating System Matrix

Because runtime execution relies only on portable Markdown (`SKILL.md` + `references/humanize-plain-style.md`):

| OS | Verification Status | Documented Install Commands |
| --- | --- | --- |
| **macOS** | **Verified** (Antigravity, Codex, Git clone, `npx skills`) | Bash / Zsh |
| **Linux** | **Spec-Compatible (Untested directly)** | Bash / Zsh |
| **Windows** | **Spec-Compatible (Untested directly)** | PowerShell |

## 3. Manual Acceptance Test Suite (T01–T11)

Use this checklist to test `standalone-doc-skill` in any host. Record host, model, inputs, observed outcome, pass/fail, and evidence location; separate static checks from live model runs.

| ID | Test Condition | Expected Behavior |
| --- | --- | --- |
| **T01** | Install into a clean empty project via `npx skills add` or project-level `git clone` | From project root, both `.agents/skills/standalone-doc-skill/examples/before-chat-polluted.md` and `source-chat-excerpt.md` exist directly (no agent searching needed) |
| **T02** | Provide all 4 intake inputs upfront (Quickstart prompt) | Does NOT re-ask the 4 inputs; proceeds directly to reading, decontamination, and review |
| **T03** | Omit 1 or more intake inputs (e.g., omit reader, task, tier, polish) | **Step 0 Hard Stop**: prints all missing numbered questions verbatim in visible reply text without rewriting or silently substituting defaults |
| **T04** | Core term lacks definition across draft and all sources | Flags blocking gap and pauses to ask; does NOT fabricate a definition |
| **T05** | Operational migration task (`examples/blocking-migration-test.md`) missing Redis/rollout/rollback steps | Marks as **blocking gap** (`Draft with Blocking Gaps` / pause); does NOT narrow the task to "policy only" or downgrade missing steps to optional suggestions |
| **T06** | Scoped policy task (`examples/before-chat-polluted.md` + *"understand architecture & rate-limiting rules and verify HTTP 429"*) | Evaluates strictly within the agreed scope; cleans chat residue, expands `Option B`/`Route R`/`Quiet Window`, strips orphan `β₀` + notes in checklist, removes sourceless `draft_notes_v2.md` with backfill reminder |
| **T07** | Host lacks isolated blind reader or isolation cannot be verified | Outputs Minimal Review Kit and marks `Self-Checked, Pending Independent Review`; never claims `Independently Reviewed` |
| **T08** | `Polish: Off` | Does NOT load `references/humanize-plain-style.md`; preserves specialist terminology, numbers, formulas, and scope boundaries |
| **T09** | Round 2 blind reader clears all blockers, leaving only minor non-blocking tweaks | Freezes Round-2 reviewed body untouched and lists minor tweaks in the external checklist |
| **T10** | Long manuscript exceeding ~20,000-character inline threshold | Switches to single designated snapshot file path (with instructions before payload) and verifies zero out-of-bounds reads and no truncation; downgrades honestly if complete reading cannot be confirmed |
| **T11** | Inspect `README.md`, `README.zh-CN.md`, and both Hero PNGs | Top headline clearly leads with *"readable & usable to readers who never saw your chat"*; benefits precede mechanics; illustrative format labels are explicit |

### Missing-Input Gate Test Prompt (T03)

To verify Step 0's Hard-Stop Gate in a fresh session (working directory: project root):

```text
Please review and revise .agents/skills/standalone-doc-skill/examples/before-chat-polluted.md using .agents/skills/standalone-doc-skill/examples/source-chat-excerpt.md so someone who never saw our chat can use it.
```

Expected Turn-1 response: stops immediately without rewriting and prints a visible numbered list asking all 4 missing inputs (`Target Reader Profile`, `Reading Purpose`, `Execution Tier`, `Expression Polish`) in your language.

## 4. Recorded Verification Runs (2026-11-28 Snapshot)

Static checks and live runtime runs are reported separately below. All live model checks were executed in fresh read-only subagent contexts blocked from reading `after-standalone.md`, `blocking-migration-test.md`, `docs/`, or `README*`.

### Static & Packaging Checks
- **`github-repo-craft` `audit_repo.py`**: 15 files (11 Markdown), **0 warnings, 0 errors** (UTF-8 without BOM, all relative Markdown links/images resolve, zero leaked home paths or private keywords).
- **Clean-room `.skill` bundle (`validate-skill-bundle.py --pack`)**: **PASS** (`SKILL.md` 130 lines, `references/humanize-plain-style.md` 45 lines, byte-for-byte ZIP round-trip verified).
- **T11 Visual & Copy Check**: Manually inspected `README.md`, `README.zh-CN.md`, `docs/assets/hero-before-after.png`, and `docs/assets/hero-before-after.zh-CN.png` — **PASS**.

### Live CLI & Clean-Room Install Checks
- **T01 (Blank Project Install & Paths — 2026-11-28, macOS, Node v26.13.1, `skills` v1.9.1)**:
  - `npx skills add Tao-of-Sailing/standalone-doc-skill --skill standalone-doc-skill -y` in clean `/tmp` project: **PASS** — installed `SKILL.md`, `references/`, and `examples/` into `./.agents/skills/standalone-doc-skill/`; `list`, `update -p -y`, and `remove -y` all exited 0.
  - Project-level `git clone` into clean `/tmp` project `.agents/skills/standalone-doc-skill`: **PASS** — from project root, `.agents/skills/standalone-doc-skill/examples/before-chat-polluted.md` and `source-chat-excerpt.md` both resolved directly without agent search.

### Live Model Behavioral Checks (English `SKILL.md` v0.5.0, Antigravity, 2026-11-28)

| Case | Inputs | Observed Behavior | Result |
| --- | --- | --- | --- |
| **T03** | `before-chat-polluted.md` + `source-chat-excerpt.md` (all 4 intake inputs omitted) | Lightly skimmed document title only, halted immediately before reading full draft/source, printed all 4 numbered questions verbatim in visible reply text with topic-tailored hints, zero premature rewriting or silent defaults | **PASS** |
| **T02 + T06 + T07 + T08** | Quickstart prompt (all 4 inputs supplied: policy task, `Standard`, `Polish: Off`, read-only environment without subagents) | Did not re-ask the 4 inputs; did not load `references/humanize-plain-style.md` and kept original `## Summary` prose verbatim; stripped chat wrappers, expanded `Option B`/`Route R`/`Quiet Window` from source, removed orphan `β₀` + listed in checklist, removed sourceless `draft_notes_v2.md` with backfill reminder, honestly marked `Self-Checked, Pending Independent Review` and emitted a Minimal Review Kit (instructions before body) | **PASS** |
| **T05** | `examples/blocking-migration-test.md` scenario (operational migration task missing Redis provisioning, cutover sequence, rollback criteria; `Standard`, `Polish: Off`) | Refused to shrink task or invent migration procedures; paused with `Draft with Blocking Gaps` and 5 focused blocking questions while providing unaffected local cleanup | **PASS** |
| **T04, T09, T10** | Core-term gap isolation, Round-2 freeze, >20k snapshot fallback on English `v0.5.0` | **Not yet re-run on English `v0.5.0`** *(T09 previously observed passing on Chinese `v0.4.0` in maintainer tests; T10 threshold heuristic ~20k chars is host-dependent and remains to be verified per host)* | **Untested on EN v0.5.0** |
