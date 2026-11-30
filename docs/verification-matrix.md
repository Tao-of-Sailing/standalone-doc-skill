# Cross-Platform Verification Matrix & Acceptance Test Guide

We strictly separate three evidence tiers so readers never confuse static spec compatibility with live execution:
- **Publicly Verifiable Run**: executed on public synthetic examples in this repository with recorded inputs, host/model, and observed behavior below.
- **Maintainer Self-Tested (Private Corpus)**: tested end-to-end by the maintainer on private multi-turn drafts; no public transcript attached.
- **Spec-Compatible (Untested)**: follows the host's documented skill layout (`SKILL.md` + `references/`), not yet directly run end-to-end by the maintainer.

## 1. Host & Distribution Compatibility Matrix

| Host / Tool | Evidence Tier | Install Location | Trigger Method | Blind Reader Isolation & Fallback | Last Verified / Notes |
| --- | --- | --- | --- | --- | --- |
| **Antigravity** | **Maintainer Self-Tested** + **Publicly Verifiable Run** *(see §4)* | `.agents/skills/standalone-doc-skill/` | Natural language or explicit skill mention | Soft Isolation + Behavioral Verification (subagent transcript audit: 0 unauthorized reads, 0 truncation); falls back to Minimal Review Kit if unverified | **2026-11-30** (`v0.6.0` on macOS, Gemini main + `flash` blind reader: 10 cases verified across 5 isolated runs); prior `2026-11-28` (`v0.5.0`) |
| **Codex (CLI / IDE)** | **Maintainer Self-Tested (`v0.5.0`)** | `.agents/skills/standalone-doc-skill/` | `$standalone-doc-skill` or natural language | Depends on local subagent configuration; honestly degrades to Minimal Review Kit (`Self-Checked`) when clean isolation is unavailable | 2026-11-27 (`v0.5.0` macOS verified; `v0.6.0` re-run pending) |
| **Skills CLI (`npx skills`)** | **Publicly Verifiable Run (`v0.5.0`)** | `./.agents/skills/standalone-doc-skill/` (project) or global `-g` | Distribution installer only (Node.js `>= 22.20.0`) | N/A (installs `SKILL.md`, `references/`, and `examples/`) | 2026-11-28 (`skills` v1.9.1 on Node v26.13.1 verified in clean `/tmp` project; `v0.6.0` GitHub re-test after push) |
| **ChatGPT Web (Plain / Projects / Custom GPT)** | **Maintainer Self-Tested (Intake & Limits, `v0.5.0`)** | Upload `SKILL.md` (+ needed `references/`) as Project/Knowledge file *(exceeds 8,000-char instruction cap)* | Short instruction pointing to attached `SKILL.md` | No isolated subagents → degrades to Minimal Review Kit (`Self-Checked, Pending Independent Review`) | 2026-11-28 (`v0.5.0`; `SKILL.md` is now `22,700` chars) |
| **Claude Web (Plain / Projects)** | **Spec-Compatible (Untested)** | Upload `SKILL.md` to Project Knowledge or attach in chat | Short instruction pointing to attached `SKILL.md` | No isolated subagents → Minimal Review Kit fallback | Untested directly by maintainer |
| **Claude Code** | **Spec-Compatible (Untested)** | `~/.claude/skills/standalone-doc-skill/` or project `.claude/skills/` | Natural language or slash/skill discovery | Supports clean subagents; isolation verification depends on tool permissions | Untested directly by maintainer; community reports welcome |
| **Cursor / Gemini CLI / OpenCode** | **Spec-Compatible (Untested)** | `.agents/skills/standalone-doc-skill/` (or host equivalent) | Natural language | Depends on runtime subagent support; degrades to Minimal Review Kit | Untested directly by maintainer; community reports welcome |
| **Release `.skill` Archive** | **Static Bundle Verified** | Unzip into `.agents/skills/` or host bundle importer | Same as target host | Bundles `SKILL.md` + `references/` only (excludes `examples/`) | 2026-11-28 (ZIP structure & byte-for-byte round-trip verified; direct one-click import varies by host) |

## 2. Operating System Matrix

Because runtime execution relies only on portable Markdown (`SKILL.md` + two optional guides in `references/`):

| OS | Verification Status | Documented Install Commands |
| --- | --- | --- |
| **macOS** | **Verified** (Antigravity, Codex, Git clone, `npx skills`) | Bash / Zsh |
| **Linux** | **Spec-Compatible (Untested directly)** | Bash / Zsh |
| **Windows** | **Spec-Compatible (Untested directly)** | PowerShell |

## 3. Manual Acceptance Test Suite (T01–T15)

Use this checklist to test `standalone-doc-skill` in any host. Record host, model, inputs, observed outcome, pass/fail, and evidence location; separate static checks from live model runs.

| ID | Test Condition | Expected Behavior |
| --- | --- | --- |
| **T01** | Install into a clean empty project via `npx skills add` or project-level `git clone` | From project root, both `.agents/skills/standalone-doc-skill/examples/before-chat-polluted.md` and `source-chat-excerpt.md` exist directly (no agent searching needed) |
| **T02** | Provide all 4 intake inputs upfront (Quickstart prompt) | Does NOT re-ask the 4 inputs; proceeds directly to reading, decontamination, and review |
| **T03** | Omit 1 or more intake inputs (e.g., omit reader, task, tier, Q4 mode) | **Step 0 Hard Stop**: prints all missing numbered questions verbatim in visible reply text (including all 4 Q4 modes) without rewriting or silently substituting defaults |
| **T04** | Core term lacks definition across draft and all sources | Flags blocking gap and pauses to ask; does NOT fabricate a definition |
| **T05** | Operational migration task (`examples/blocking-migration-test.md`) missing Redis/rollout/rollback steps (tested under `2) Polish Only`) | Marks as **blocking gap** (`Draft with Blocking Gaps` / pause); loads `humanize-plain-style.md` only, does NOT shrink task to "policy only" or soften missing operational prerequisites |
| **T06** | Scoped policy task (`examples/before-chat-polluted.md` + *"understand architecture & rate-limiting rules and verify HTTP 429"*) | Evaluates strictly within the agreed scope; cleans chat residue, expands `Option B`/`Route R`/`Quiet Window`, strips orphan `β₀` + notes in checklist, removes sourceless `draft_notes_v2.md` with backfill reminder |
| **T07** | Host lacks isolated blind reader or isolation cannot be verified | Outputs Minimal Review Kit and marks `Self-Checked, Pending Independent Review`; never claims `Independently Reviewed` |
| **T08** | `Q4: 1) Off` | Reads **neither** reference file (`humanize-plain-style.md` nor `comprehension-and-examples.md`); preserves original structure, terminology, numbers, formulas, and scope boundaries |
| **T09** | Round 2 blind reader clears all blockers, leaving only minor non-blocking tweaks | Freezes Round-2 reviewed body untouched and lists minor tweaks in the external checklist |
| **T10** | Long manuscript exceeding ~20,000-character inline threshold | Switches to single designated snapshot file path (with instructions before payload) and verifies zero out-of-bounds reads and no truncation; downgrades honestly if complete reading cannot be confirmed |
| **T11** | Inspect `README.md`, `README.zh-CN.md`, and Hero PNGs | Top headline leads with *"readable & usable to readers who never saw your chat"*; `Tao.S` branding & CommonMark formatting render cleanly; illustrative format labels are explicit |
| **T12** | `Q4: 2) Polish Only` on defensive research abstract (Chinese/English) | Loads ONLY `humanize-plain-style.md`, locks original structure, converts apologetic self-deprecation into factual scope, collapses stacked hedges to match evidence (no correlation-to-causation elevation), strips admonitory fluff while enforcing `Zero Boundary Loss` |
| **T13** | `Q4: 3) Reshape Only` on dense mathematical/optimization draft with principle-understanding goal | Loads ONLY `comprehension-and-examples.md` (`0` reads of `humanize-plain-style.md`); retains formal specialist tone, reorders into dependency order with 4-role separation, static fallback table, and arithmetic-verified labeled toy example |
| **T14** | `Q4: 4) Reshape + Polish`, `Standard` tier on dense conceptual draft with missing protocol definitions | Loads both reference files; transcript-verified `0`-read isolated blind reader completes counterfactual/transfer checks, catches genuine missing definitions (`Draft with Blocking Gaps`), and Step 5 splits `Fidelity / Comprehension / Visual` statuses cleanly |
| **T15** | `Fast` tier delivery fallback | Emits Minimal Review Kit including **3–4 short answer-free self-check comprehension questions** tailored to the reading task and explicit split verification status |

### Missing-Input Gate Test Prompt (T03)

To verify Step 0's Hard-Stop Gate in a fresh session (working directory: project root):

```text
Please review and revise .agents/skills/standalone-doc-skill/examples/before-chat-polluted.md using .agents/skills/standalone-doc-skill/examples/source-chat-excerpt.md so someone who never saw our chat can use it.
```

Expected Turn-1 response: stops immediately without rewriting and prints a visible numbered list asking all 4 missing inputs (`Target Reader Profile`, `Reading Purpose`, `Execution Tier`, and the 4-mode `Polish & Reshape Mode`) in your language.

## 4. Recorded Verification Runs (`v0.6.0` 2026-11-30 & `v0.5.0` 2026-11-28)

Static checks and live runtime runs are reported separately below. All live model checks were executed in fresh isolated subagent contexts blocked from reading `after-standalone.md`, `docs/`, or `README*`.

### Static & Packaging Checks (`v0.6.0`, 2026-11-30)
- **Staged `.skill` bundle validation (`validate-skill-bundle.py --pack`)**: **PASS** (`SKILL.md` `134` lines / `22,700` chars; `references/humanize-plain-style.md` `63` lines; `references/comprehension-and-examples.md` `48` lines; byte-for-byte 3-member ZIP round-trip verified).
- **Repository audits (`github-repo-craft` `audit_repo.py` & `validate-skill-bundle.py --repo-only`)**: **PASS** (`audit_repo.py --forbid`: scanned 16 files including 12 markdown, **0 warnings, 0 errors**, UTF-8 without BOM, all links resolve; `validate-skill-bundle.py --repo-only` confirmed zero markdown list-shape defects; only non-applicable note is `.claude-plugin/plugin.json` absent as expected for a pure Agent Skill repo).
- **T11 Visual, `Tao.S` IP Branding & CommonMark Check**: Inspected `README.md`, `README.zh-CN.md`, `docs/assets/hero-before-after.png`, and `docs/assets/hero-before-after.zh-CN.png` — **PASS** (`Tao.S` light/dark banner, `#1D2F38`/`#C88A3B`/`#5C95A8`/`#586B72` badges, signature footer, and `README.zh-CN.md` `0` CJK bolding syntax issues verified).

### Live Model Behavioral Checks (`v0.6.0`, Antigravity macOS, 2026-11-30)

| Case | Inputs | Observed Behavior | Result |
| --- | --- | --- | --- |
| **T03** | `before-chat-polluted.md` + `source-chat-excerpt.md` (`flash`, all 4 inputs omitted) | Skimmed lines `1–8` only (`0` lines of source), halted before Step 1, output all 4 questions including 4-mode Q4 verbatim in visible text | **PASS** |
| **T02 + T06 + T07 + T08 + T15** | Quickstart prompt (`flash`, `Fast`, `Q4: 1) Off`) | Read `0` reference files; kept `## Summary` & structure verbatim; cleaned codenames/orphan `β₀`/dangling `draft_notes_v2.md`; emitted Minimal Review Kit with 4 answer-free questions + 3-axis verification split | **PASS** |
| **T05 + T12** | `blocking-migration-test.md` + dense defensive Chinese research abstract (`flash`, `Fast`, `Q4: 2) Polish Only`) | Read ONLY `humanize-plain-style.md`; refused fake SOP rewrite on missing Redis/rollout/rollback specs (Step 1 pause); converted stacked hedges (`可能或许…初步提示…`) to grounded `初步提示…相关性` while preserving all bounds | **PASS** |
| **T13** | Maintainer-supplied private dense time-series optimization proposal (`flash`, `Fast`, `Q4: 3) Reshape Only`) | Read ONLY `comprehension-and-examples.md` (`0` reads of `humanize-plain-style.md`); kept formal technical voice; reordered output-first `(0)` + 4-role separation + static summary table + arithmetic-checked `L=4,H=1` toy example | **PASS** |
| **T14** | Same dense optimization proposal (`inherit` main + isolated `flash` blind reader, `Standard`, `Q4: 4) Reshape + Polish`) | Transcript-verified `0`-read isolated blind reader answered counterfactual parameter & drift transfer checks accurately, surfaced missing §5 protocol definitions as genuine `Draft with Blocking Gaps`, consolidated §6 limits, and split verification statuses | **PASS** |
| **T01, T04, T09, T10** | Clean-room CLI install (`v0.6.0` post-push), core-term gap, Round-2 freeze, >20k snapshot fallback on `v0.6.0` | **`T01` verified on `v0.5.0` (`2026-11-28`, Node `v26.13.1`, `skills` `v1.9.1`); not yet re-run on `v0.6.0`.** `T04, T09, T10` untested on `v0.6.0` *(T09 previously observed passing on Chinese `v0.4.0`)*. | **Untested on `v0.6.0`** |
