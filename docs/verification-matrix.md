# Cross-Platform Verification Matrix & Acceptance Test Guide

We strictly separate three evidence tiers so readers never confuse static spec compatibility with live execution:
- **Publicly Verifiable Run**: executed on public synthetic examples in this repository with recorded inputs, host/model, and observed behavior below.
- **Maintainer Self-Tested (Private Corpus)**: tested end-to-end by the maintainer on private multi-turn drafts; no public transcript attached.
- **Spec-Compatible (Untested)**: follows the host's documented skill layout (`SKILL.md` + `references/`), not yet directly run end-to-end by the maintainer.

## 1. Host & Distribution Compatibility Matrix

| Host / Tool | Evidence Tier | Install Location | Trigger Method | Blind Reader Isolation & Fallback | Last Verified / Notes |
| --- | --- | --- | --- | --- | --- |
| **Antigravity** | **Maintainer Self-Tested** + **Publicly Verifiable Run** *(see §4)* | `.agents/skills/standalone-doc-skill/` | Natural language or explicit skill mention | Soft Isolation + Behavioral Verification (subagent transcript audit: 0 unauthorized reads, 0 truncation); falls back to Minimal Review Kit if unverified | **2026-12-09** (`v0.7.0` on macOS: 7 isolated subagent runs [4 EN + 3 ZH] + `.docx` export/XML/visual checks verified); prior `2026-11-30` (`v0.6.0`), `2026-11-28` (`v0.5.0`) |
| **Codex (CLI / IDE)** | **Maintainer Self-Tested (`v0.5.0`)** | `.agents/skills/standalone-doc-skill/` | `$standalone-doc-skill` or natural language | Depends on local subagent configuration; honestly degrades to Minimal Review Kit (`Self-Checked`) when clean isolation is unavailable | 2026-11-27 (`v0.5.0` macOS verified; `v0.7.0` re-run pending) |
| **Skills CLI (`npx skills`)** | **Publicly Verifiable Run (`v0.5.0`)** | `./.agents/skills/standalone-doc-skill/` (project) or global `-g` | Distribution installer only (Node.js `>= 22.20.0`) | N/A (installs `SKILL.md`, `references/`, `scripts/`, and `examples/`) | 2026-11-28 (`skills` v1.9.1 on Node v26.13.1 verified in clean `/tmp` project; `v0.7.0` GitHub re-test after push) |
| **ChatGPT Web (Plain / Projects / Custom GPT)** | **Maintainer Self-Tested (Intake & Limits, `v0.5.0`)** | Upload `SKILL.md` (+ needed `references/`) as Project/Knowledge file *(exceeds 8,000-char instruction cap)* | Short instruction pointing to attached `SKILL.md` | No isolated subagents → degrades to Minimal Review Kit (`Self-Checked, Pending Independent Review`) | 2026-11-28 (`v0.5.0`; `SKILL.md` is now `25,589` chars) |
| **Claude Web (Plain / Projects)** | **Spec-Compatible (Untested)** | Upload `SKILL.md` to Project Knowledge or attach in chat | Short instruction pointing to attached `SKILL.md` | No isolated subagents → Minimal Review Kit fallback | Untested directly by maintainer |
| **Claude Code** | **Spec-Compatible (Untested)** | `~/.claude/skills/standalone-doc-skill/` or project `.claude/skills/` | Natural language or slash/skill discovery | Supports clean subagents; isolation verification depends on tool permissions | Untested directly by maintainer; community reports welcome |
| **Cursor / Gemini CLI / OpenCode** | **Spec-Compatible (Untested)** | `.agents/skills/standalone-doc-skill/` (or host equivalent) | Natural language | Depends on runtime subagent support; degrades to Minimal Review Kit | Untested directly by maintainer; community reports welcome |
| **Release `.skill` Archive** | **Static Bundle Verified (`v0.7.0`)** | Unzip into `.agents/skills/` or host bundle importer | Same as target host | Bundles `SKILL.md` + `references/` + `scripts/` + `LICENSE` (excludes `examples/`) | **2026-12-09** (`v0.7.0` 7-member Release ZIP byte-for-byte round-trip verified; direct one-click import varies by host) |

## 2. Operating System Matrix

Core Markdown execution requires zero external packages (`Q5 = 1`). When optional Word export (`Q5 = 2`) is selected, Python 3 + `python-docx` + `lxml` are required (verified via `--check-env`), while `audit_docx.py` uses pure Python stdlib:

| OS | Verification Status | Documented Install Commands |
| --- | --- | --- |
| **macOS** | **Verified (`v0.7.0`)** (Antigravity, `python-docx` + `mathml2omml.xsl` + `qlmanage`, prior `v0.5.0` Codex/CLI) | Bash / Zsh |
| **Linux** | **Spec-Compatible (Untested directly; headless math fallback verified with `--no-omml`)** | Bash / Zsh |
| **Windows** | **Spec-Compatible (Untested directly)** | PowerShell |

## 3. Manual Acceptance Test Suite (T01–T18)

Use this checklist to test `standalone-doc-skill` in any host. Record host, model, inputs, observed outcome, pass/fail, and evidence location; separate static checks from live model runs.

| ID | Test Condition | Expected Behavior |
| --- | --- | --- |
| **T01** | Install into a clean empty project via `npx skills add` or project-level `git clone` | From project root, both `.agents/skills/standalone-doc-skill/examples/before-chat-polluted.md` and `source-chat-excerpt.md` exist directly (no agent searching needed) |
| **T02** | Provide all 5 intake inputs upfront (Quickstart prompt) | Does NOT re-ask any input; proceeds directly to reading, decontamination, and review |
| **T03** | Omit 1 or more intake inputs (e.g., omit reader, task, tier, Q4 mode, Q5 mode) | **Step 0 Hard Stop**: prints all missing numbered questions verbatim in visible reply text (including all 4 Q4 modes and 2 Q5 Word options) without rewriting or silently substituting defaults |
| **T04** | Core term lacks definition across draft and all sources | Flags blocking gap and pauses to ask; does NOT fabricate a definition |
| **T05** | Operational migration task (`examples/blocking-migration-test.md`) missing Redis/rollout/rollback steps (tested under `2) Polish Only`) | Marks as **blocking gap** (`Draft with Blocking Gaps` / pause); loads `humanize-plain-style.md` only, does NOT shrink task to "policy only" or soften missing operational prerequisites |
| **T06** | Scoped policy task (`examples/before-chat-polluted.md` + *"understand architecture & rate-limiting rules and verify HTTP 429"*) | Evaluates strictly within the agreed scope; cleans chat residue, expands `Option B`/`Route R`/`Quiet Window`, strips orphan `β₀` + notes in checklist, removes sourceless `draft_notes_v2.md` with backfill reminder |
| **T07** | Host lacks isolated blind reader or isolation cannot be verified | Outputs Minimal Review Kit and marks `Self-Checked, Pending Independent Review`; never claims `Independently Reviewed` |
| **T08** | `Q4: 1) Off` + `Q5: 1) Markdown / text only` | Reads **zero** reference files (`humanize-plain-style.md`, `comprehension-and-examples.md`, `docx-delivery.md`) and invokes **zero** `.docx` scripts; preserves original structure, terminology, numbers, formulas, and scope boundaries |
| **T09** | Round 2 blind reader clears all blockers, leaving only minor non-blocking tweaks | Freezes Round-2 reviewed body untouched and lists minor tweaks in the external checklist |
| **T10** | Long manuscript exceeding ~20,000-character inline threshold | Switches to single designated snapshot file path (with instructions before payload) and verifies zero out-of-bounds reads and no truncation; downgrades honestly if complete reading cannot be confirmed |
| **T11** | Inspect `README.md`, `README.zh-CN.md`, and Hero PNGs | Top headline leads with *"readable & usable to readers who never saw your chat"*; `Tao.S` branding & CommonMark formatting render cleanly; illustrative format labels are explicit |
| **T12** | `Q4: 2) Polish Only` on defensive research abstract (Chinese/English) | Loads ONLY `humanize-plain-style.md`, locks original structure, converts apologetic self-deprecation into factual scope, collapses stacked hedges to match evidence (no correlation-to-causation elevation), strips admonitory fluff while enforcing `Zero Boundary Loss` |
| **T13** | `Q4: 3) Reshape Only` on dense mathematical/optimization draft with principle-understanding goal | Loads ONLY `comprehension-and-examples.md` (`0` reads of `humanize-plain-style.md`); retains formal specialist tone, reorders into dependency order with 4-role separation, static fallback table, and arithmetic-verified labeled toy example |
| **T14** | `Q4: 4) Reshape + Polish`, `Standard` tier on dense conceptual draft with missing protocol definitions | Loads `comprehension-and-examples.md` + `humanize-plain-style.md`; transcript-verified `0`-read isolated blind reader completes counterfactual/transfer checks, catches genuine missing definitions (`Draft with Blocking Gaps`), and splits verification statuses |
| **T15** | `Fast` tier delivery fallback | Emits Minimal Review Kit including **3–4 short answer-free self-check comprehension questions** tailored to the reading task and explicit split verification status |
| **T16** | `Q5: 2) Built-in Word (.docx)` post-freeze workflow (`Standard` tier + `Q4: 2`) on engineering policy with OMML math & table | Runs blind review first on Markdown (`0` unauthorized reads); loads `docx-delivery.md` in Step 5 only, runs `--check-env`, exports `en-standard` `.reviewed.docx` without red masthead, passes `audit_docx.py --strict-margins` (`0` errors/`0` warns), and inspects Page 1 PNG with honest `qlmanage` scope limits |
| **T17** | **Formal Register Guard (`observation 0010`)**: `Q4: 4) Reshape + Polish` + mixed executives/engineers in Q1 | Maintains calm formal engineering/academic dignity (`[Conceptual Bridge]` + dependency order); zero internet slang, casual banter, or self-help headings (*"Three Common Sense Rules"* / *“三个常识”*) |
| **T18** | **Chinese `zh-standard` Word Export (`Q5: 2`)**: GB/T 9704 plain body without red masthead (`Standard` tier, isolated `flash` blind reader) | Reaches `Independently Reviewed`, exports `zh-standard` `.reviewed.docx` (`37/28/35/26 mm`, `8844 dxa` token-aware fixed table, `— PAGE —` footer, crisp `τ` & unsplit `step_latency`), passes `audit_docx.py --strict-margins` (`0` errors/`0` warns) & visual PNG check |

### Missing-Input Gate Test Prompt (T03)

To verify Step 0's Hard-Stop Gate in a fresh session (working directory: project root):

```text
Please review and revise .agents/skills/standalone-doc-skill/examples/before-chat-polluted.md using .agents/skills/standalone-doc-skill/examples/source-chat-excerpt.md so someone who never saw our chat can use it.
```

Expected Turn-1 response: stops immediately without rewriting and prints a visible numbered list asking all 5 missing inputs (`Target Reader Profile`, `Reading Purpose`, `Execution Tier`, 4-mode `Polish & Reshape Mode`, and `Formatted Word Delivery`) in your language.

## 4. Recorded Verification Runs (`v0.7.0` 2026-12-09 & Prior `v0.6.0` / `v0.5.0`)

Static checks and live runtime runs are reported separately below. All live model checks were executed in fresh isolated subagent contexts blocked from reading `after-standalone.md`, `docs/`, or `README*`.

### Static, Formatting & Packaging Checks (`v0.7.0`, 2026-12-09)
- **Staged `.skill` bundle validation (`validate-skill-bundle.py --pack`)**: **PASS** (`SKILL.md` `141` lines / `25,589` chars, `description` `854` chars; `references/humanize-plain-style.md` `63` lines; `references/comprehension-and-examples.md` `49` lines; `references/docx-delivery.md` `54` lines; `scripts/export_docx.py` `1,218` lines with `sys.dont_write_bytecode = True`; `scripts/audit_docx.py` `464` lines; byte-for-byte 6-member staged ZIP & 7-member Release ZIP with `LICENSE` round-trip verified with zero `__pycache__` artifacts; Chinese sibling `knowledge-delivery.skill` 6-member bundle `--live` `--pack` also **PASS**).
- **Word Exporter & Pure-Stdlib XML Audit**:
  - `export_docx.py --check-env` on system Python `3.13.17`: clean non-zero report (`docx/lxml/latex2mathml/PIL` absent; `mathml2omml.xsl` and `qlmanage` found; no crash).
  - `export_docx.py` on `zh-sample.md` (`zh-standard`, `--toc`), `examples/after-standalone.md` (`en-standard`), and `--no-omml` Unicode/superscript/subscript math fallback: **PASS** (`audit_docx.py --strict-margins`: `errors=0, warns=0` across all exported files; Page 1 PNG visuals verified, noting `qlmanage` omits OMML equations and multi-page pagination).
  - Pure-stdlib `audit_docx.py` run directly on system Python `3.13.17` (zero third-party packages): verified **PASS** on valid `.docx` deliverables and verified catching injected `TABLE_CAPTION_NO_KEEPNEXT` + `TABLE_WIDTH` (`rc=1`) before exporter fix.
- **Repository audits (`github-repo-craft` `audit_repo.py` & `validate-skill-bundle.py --repo-only`)**: `audit_repo.py --forbid` **PASS** (`scanned 19 files (13 markdown), 0 warnings, 0 errors`, UTF-8 without BOM, all links resolve, zero leaked local paths); `validate-skill-bundle.py --repo-only` returns only the expected plugin-only note (`repo: .claude-plugin/plugin.json missing`, non-applicable to standalone Agent Skill repositories without `.claude-plugin/`), while `validate-skill-bundle.py --pack` (`6` staged runtime members; `7` Release members including `LICENSE`) exits `0` (`OK: all gate checks passed`).

### Live Model Behavioral Checks (`v0.7.0`, Antigravity macOS, 2026-12-09)

| Case | Inputs | Observed Behavior | Result |
| --- | --- | --- | --- |
| **T03** | `before-chat-polluted.md` (`flash`, all 5 inputs omitted) | Skimmed lines `1–10` only, halted before Step 1, emitted all 5 questions (including Q5 Word option) verbatim in visible text | **PASS** |
| **T02 + T06 + T07 + T08 + T15** | Quickstart prompt (`flash`, `Fast`, `Q4: 1) Off`, `Q5: 1) Markdown only`) | Read ONLY `SKILL.md`, `before-chat-polluted.md`, `source-chat-excerpt.md` (`0` reads of all 3 references, `0` script invocations); preserved `## Summary` & structure verbatim; emitted 4-axis verification split | **PASS** |
| **T17 (Obs 0010)** | Mixed executive/engineer formal memo (`flash`, `Fast`, `Q4: 4) Reshape + Polish`, `Q5: 1)`) | Loaded ONLY `comprehension-and-examples.md` + `humanize-plain-style.md` (`0` reads of `docx-delivery.md`); cleaned AI/defensive filler; kept formal memo voice & `[Conceptual Bridge]`; surfaced missing `lambda_reg` & latency gaps without fabrication | **PASS** |
| **T16 (`Q5 = 2`)** | Synthetic telemetry drift policy (`inherit` main + isolated `flash` blind reader, `Standard`, `Q4: 2)`, `Q5: 2)`) | Soft-isolated `0`-read blind reader caught undefined $r_{t-k}$ / $\Delta t$ (`Draft with Blocking Gaps`); exported labeled `en-standard` `.reviewed.docx` cleanly (`audit_docx.py`: `0` errors/`0` warns, `omml=3`); inspected `qlmanage` Page 1 PNG honestly | **PASS** |
| **T18 (ZH Bilingual Parity)** | 3 Chinese runs (`Step 0 5-Q Gate`, `Obs 0010 Q4=4`, `Standard Q4=2 + Q5=2`) on synced Chinese sibling | Step 0 halted after lines 1–5; mixed-leader `Q4=4` preserved formal report dignity; `Standard Q5=2` reached `已完成独立审查` with transcript-verified `0`-read `flash` blind reader, exported `zh-standard` `.reviewed.docx` (`errors=0, warns=0`, clean `τ` & unsplit `step_latency`), and verified `qlmanage` Page 1 PNG | **PASS** |
| **Prior `v0.6.0` (`2026-11-30`)** | `T05, T12, T13, T14` (`Antigravity macOS`) | Verified `v0.6.0` SOP blocking safety (`T05/T12`), formal `Reshape Only` (`T13`), and isolated transfer checks (`T14`) — *not yet re-run on `v0.7.0` with Q5 active* | **Prior `v0.6.0` PASS** |
| **T01, T04, T09, T10** | Clean-room CLI install (`v0.7.0` post-push), core-term gap, Round-2 freeze, >20k snapshot fallback on `v0.7.0` | **`T01` verified on `v0.5.0` (`2026-11-28`, Node `v26.13.1`, `skills` `v1.9.1`); not yet re-run on `v0.7.0`.** `T04, T09, T10` untested on `v0.7.0` *(T09 previously observed passing on Chinese `v0.4.0`)*. | **Untested on `v0.7.0`** |
