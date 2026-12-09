<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-standalone-doc-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-standalone-doc-light.png" />
    <img alt="standalone-doc-skill · 航道 Tao.S" src="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-standalone-doc-light.png" width="100%" />
  </picture>
</p>

# standalone-doc-skill

**Make AI chat drafts clear and usable to readers who never saw your chat.**

Stop shipping chat-polluted docs — fill missing context from source material, explain carry-over terms and orphaned symbols, optionally reshape dense structure or clean defensive/AI phrasing, and let a fresh blind reader check standalone readability.

[![航道 Tao.S](https://img.shields.io/badge/%E8%88%AA%E9%81%93-Tao.S-C88A3B?style=flat-square&labelColor=1D2F38)](https://github.com/Tao-of-Sailing)
[![License: MIT](https://img.shields.io/badge/License-MIT-586B72?style=flat-square&labelColor=1D2F38)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Agent_Skills-SKILL.md-5C95A8?style=flat-square&labelColor=1D2F38)](https://agentskills.io/)
[![Version](https://img.shields.io/badge/version-0.7.0-586B72?style=flat-square&labelColor=1D2F38)](CHANGELOG.md)
[![Dependencies](https://img.shields.io/badge/core_dependencies-none-5C95A8?style=flat-square&labelColor=1D2F38)](#what-it-is-and-what-you-provide)

**English** | [简体中文](README.zh-CN.md)

---

![Before and After comparison showing how standalone-doc-skill turns a chat-polluted AI draft into a clear, usable standalone document](docs/assets/hero-before-after.png)

*100% synthetic format illustration showing expected structure, not a recorded live log. Full runnable inputs, expected format, and a blocking operational test case live in [examples/before-chat-polluted.md](examples/before-chat-polluted.md), [examples/source-chat-excerpt.md](examples/source-chat-excerpt.md), [examples/after-standalone.md](examples/after-standalone.md), and [examples/blocking-migration-test.md](examples/blocking-migration-test.md).*

---

## The Pain Point: Context Pollution

You co-write a design doc, report, or paper over 20 turns of AI chat. **To you, the final draft reads effortlessly** — because your brain fills in every decision from the past hour.

**To a colleague, advisor, or client who never saw your chat, it is full of hidden traps:**

- **Undefined chat codenames**: *"Option B outperforms Route R from earlier..."*
- **Cross-material carry-over terms**: unexplained terms like `Quiet Window` inherited from a prior document the reader never received.
- **Unattached private references & orphaned symbols**: citations to missing files (`draft_notes_v2.md`) or a variable (`β₀`) defined once inline and never used again.
- **Chat residue & AI clichés**: *"Great point — updated per our discussion!"*, *"marks a pivotal milestone in a robust, seamless paradigm"*, *"Let me know if you'd like slides!"*.

Asking an AI to *"polish this"* improves phrasing — **not context blindness**. A model that just read your whole chat shares your blind spots, or may invent plausible-sounding explanations when sources are missing.

---

## How It Compares to Generic Polishing & Style-Only Tools

| Focus Area | Generic *"Polish This"* Prompt | Style-Focused De-AI Skill (e.g., [`blader/humanizer`](https://github.com/blader/humanizer)) | `standalone-doc-skill` |
| --- | --- | --- | --- |
| Primary scope | Surface grammar, clarity, and phrasing | Detecting and removing AI writing telltales & prose clichés | Making multi-turn drafts readable and usable without chat history |
| Chat codenames & prior-doc carry-over terms | Depends on ad-hoc prompting | Outside core focus (prose style) | Expands strictly from supplied sources; pauses on missing core terms |
| Orphaned symbols & dangling unattached files | Rarely audited systematically | Outside core focus | Bidirectional audit + explicit backfill reminder in external checklist |
| Dense ordering & abstract math/mechanisms | May alter formulas or invent analogies | Keeps source sequence intact | Optional **`Reshape`** mode reorders by reader dependency & adds conservative, arithmetic-checked labeled toy examples |
| Defensive filler & hedged prose | Often adds polite disclaimers | Strips AI clichés across prose | Optional **`Polish`** strips AI clichés + defensive hedges while strictly enforcing genre-aware `Zero Boundary Loss` |
| Operational steps, formulas & scope caveats | May soften or drop caveats | Focuses on voice rather than task-blocking gaps | Enforces 4 fidelity redlines + blocks missing operational steps (never shrinks task) |
| Formal tone under mixed audiences (`Reshape + Polish`) | Often lowers register into casual banter | Prose tone stays uniform | **Formal Register Guard** preserves engineering/academic dignity when executives or non-specialists appear in Q1 |
| Intake alignment before rewriting | Often starts rewriting immediately | Typically rewrites directly on input | Step 0 Hard-Stop Gate confirms **5 orthogonal inputs** verbatim in visible text when omitted |
| Post-review formatted Word delivery | Unaudited prose paste or ad-hoc formatting | Markdown/text only | Optional **Built-in Standard Formatted Word (`.docx`)** (`Q5 = 2`, no red masthead) runs after Step 4 freeze + pure-stdlib XML audit |
| Context-isolated blind reader check | Same-session self-check | Single-pass prose edit | Fresh zero-history reader with transfer & register checks (or Minimal Review Kit with self-check questions) |

*(Comparison reflects primary documented scope as of `blader/humanizer` `SKILL.md` and `standalone-doc-skill` `v0.7.0`; complementary skills can pair together, and our optional polish manual draws inspiration from [`blader/humanizer`](https://github.com/blader/humanizer) and [`Kiterlin/anti-defensive-writing`](https://github.com/Kiterlin/anti-defensive-writing).)*

---

## What It Is & What You Provide

`standalone-doc-skill` is a **zero-dependency Markdown core Agent Skill** ([SKILL.md](SKILL.md) + three on-demand guides: [references/humanize-plain-style.md](references/humanize-plain-style.md), [references/comprehension-and-examples.md](references/comprehension-and-examples.md), and [references/docx-delivery.md](references/docx-delivery.md)) plus optional local `.docx` helper scripts ([scripts/export_docx.py](scripts/export_docx.py) and pure-stdlib [scripts/audit_docx.py](scripts/audit_docx.py)). Core Markdown/text review runs with **no binaries, no paid external APIs, no MCP servers, and no host-specific plugins**; the `.docx` module loads **only** when Q5 selects optional formatted Word output.

| You Provide | What `standalone-doc-skill` Produces |
| --- | --- |
| An existing draft (Markdown, plain text, pasted chat draft, or PDF/PPT/existing `.docx`) | A non-destructive revised deliverable (`<name>.reviewed.<ext>`, `<name>.reviewed.md` for PDF/PPT/`.docx`, plus optional `<name>.reviewed.docx` when Q5 = `2`) |
| Optional valid sources (conversation logs, prior reference docs, notes) | Source-grounded definitions, carry-over term explanations, symbol bridges, and (only in `Reshape` modes) labeled toy examples under strict no-fabrication bounds |
| 5 intake inputs (reader profile, reading purpose, execution tier, Q4 polish/reshape mode, Q5 Markdown-only vs. Built-in Word delivery) | An honest 3-way **Delivery Status** (`Independently Reviewed`, `Self-Checked, Pending Independent Review`, or `Draft with Blocking Gaps`) + a **5-Item Verifiable Revision Checklist** splitting `Fidelity` / `Comprehension` / `Register` / `Visual & Docx Export` checks |

**Scope & Honesty Notes:**
- **Zero dependency by default (`Q5 = 1`)**: core Markdown review needs no extra packages (normal AI client/LLM usage still applies; `npx skills` CLI requires Node.js `>= 22.20.0`). Optional Word export (`Q5 = 2`) checks for `python-docx` and `lxml` via `--check-env` (plus optional `latex2mathml` / `mathml2omml.xsl` for native OMML equations, `Pillow` for aspect-bounded images, and `soffice`+`pdftoppm` or macOS `qlmanage` for page previews); `audit_docx.py` runs on pure Python stdlib.
- **Not a from-scratch writer**: it reviews existing drafts; for PDF/PPT drafts without editable sources, it outputs Markdown and flags original figures/layout for manual backfill. When Q5 = `2`, Step 5 applies built-in plain formal formatting (`zh-standard` GB/T 9704 plain body / `en-standard` academic body, without red masthead or seals).
- **What `Independently Reviewed` means**: it certifies scoped comprehension and internal/source-consistency review under verified isolation — not an absolute guarantee of factual, academic, or production correctness, nor that an LLM can never err.
- **Language mirroring**: `SKILL.md` is authored in English with both English and Chinese residue/de-AI examples and instructs the agent to ask questions, revise, and report strictly in the user's and draft's language.

---

## Quickstart (Install & Try in 60 Seconds)

`standalone-doc-skill` uses the **same skill rules across hosts**; discovery paths, file access, blind-reader isolation capability, and highest reachable review status depend on the host (see [docs/verification-matrix.md](docs/verification-matrix.md)).

### 1. Install (Choose One)

#### Option A — Skills CLI (`npx skills`, Project-Level, Recommended)
Requires Node.js `>= 22.20.0` for the CLI tool (verified with `skills` v1.9.1; copies `SKILL.md`, `references/`, `scripts/`, and `examples/` into `./.agents/skills/standalone-doc-skill/`):

```bash
# Install into the current project
npx skills add Tao-of-Sailing/standalone-doc-skill --skill standalone-doc-skill

# Update later
npx skills update standalone-doc-skill -p

# Uninstall (removes only this skill directory)
npx skills remove standalone-doc-skill
```

#### Option B — Git Clone (No Node.js Needed)

**macOS / Linux (Bash / Zsh):**
```bash
# Project-level install (Antigravity / Codex / OpenCode / Agent Skills spec)
mkdir -p .agents/skills
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git .agents/skills/standalone-doc-skill
# Update:    git -C .agents/skills/standalone-doc-skill pull --ff-only
# Uninstall: rm -rf .agents/skills/standalone-doc-skill

# Or Claude Code user-level install
mkdir -p ~/.claude/skills
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git ~/.claude/skills/standalone-doc-skill
# Update:    git -C ~/.claude/skills/standalone-doc-skill pull --ff-only
# Uninstall: rm -rf ~/.claude/skills/standalone-doc-skill
```

**Windows (PowerShell):**
```powershell
# Project-level install
New-Item -ItemType Directory -Force -Path ".agents\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git ".agents\skills\standalone-doc-skill"
# Update:    git -C ".agents\skills\standalone-doc-skill" pull --ff-only
# Uninstall: Remove-Item -Recurse -Force ".agents\skills\standalone-doc-skill"

# Or Claude Code user-level install
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git "$HOME\.claude\skills\standalone-doc-skill"
# Update:    git -C "$HOME\.claude\skills\standalone-doc-skill" pull --ff-only
# Uninstall: Remove-Item -Recurse -Force "$HOME\.claude\skills\standalone-doc-skill"
```

#### Option C — GitHub Release `.skill` Package
Download [`standalone-doc-skill-v0.7.0.skill`](https://github.com/Tao-of-Sailing/standalone-doc-skill/releases/tag/v0.7.0) (a validated ZIP bundle containing `SKILL.md`, `references/`, `scripts/`, and `LICENSE`).
- *Note*: Direct one-click `.skill` import depends on your host; unzipping it into `.agents/skills/` or `~/.claude/skills/` works anywhere. Because `.skill` packages only the runtime skill files (not `examples/`), download [before-chat-polluted.md](examples/before-chat-polluted.md) and [source-chat-excerpt.md](examples/source-chat-excerpt.md) separately if you want to run the sample below.

#### Option D — Web Chat UIs (ChatGPT / Claude Web, No CLI)
- **Important limit**: `SKILL.md` is `25,589` characters, which exceeds OpenAI's **8,000-character** instructions cap on ChatGPT Projects and Custom GPTs. Do **not** paste the whole file into the Instructions box.
- **Recommended Web workflow**: Upload [SKILL.md](SKILL.md) (plus [references/humanize-plain-style.md](references/humanize-plain-style.md) for expression polish and/or [references/comprehension-and-examples.md](references/comprehension-and-examples.md) for comprehension reshaping) as a **Project / Knowledge file** (or attach directly in a normal chat), then add one short instruction: *"Follow all rules in the attached `SKILL.md`, including Step 0."*
- Because plain web chats cannot spawn context-isolated subagents or run Python `.docx` scripts cleanly unless code execution with `python-docx` is enabled, the skill outputs a **Minimal Review Kit** (`Self-Checked, Pending Independent Review`) with 3–4 answer-free comprehension questions that you can paste into a fresh blank chat for manual blind review.

---

### 2. Immediate First Run (Working Directory: Your Project Root)

After **project-level install** (Option A or B), run from your **project root** (where `.agents/skills/standalone-doc-skill/` exists) with all 5 inputs provided so you see the full result immediately on Turn 1:

```text
Use standalone-doc-skill.
Draft: .agents/skills/standalone-doc-skill/examples/before-chat-polluted.md
Source: .agents/skills/standalone-doc-skill/examples/source-chat-excerpt.md
Target reader: Backend engineers familiar with HTTP and rate limiting who never saw the chat.
Reading task: Understand the architecture choice and rate-limiting rules, and verify post-deploy HTTP 429 response requirements.
Tier: Standard.
Polish & Reshape Mode: 1) Off.
Formatted Word Delivery: 1) Markdown / text only.
Keep the original file and save a separate reviewed file.
If isolated blind review cannot be verified in this host, output a Minimal Review Kit and mark as Self-Checked.
```

*(Want a formal Word document after blind review? Set `Formatted Word Delivery: 2) Add Built-in Standard Formatted Word (.docx)` — Step 5 will check Python readiness and export `<name>.reviewed.docx` alongside `<name>.reviewed.md`.)*

- **Using Claude Code user-level install?** Replace `.agents/skills/standalone-doc-skill/examples/...` with `~/.claude/skills/standalone-doc-skill/examples/...` (Windows: `$HOME\.claude\skills\standalone-doc-skill\examples\...`).
- **Using inside a clone of this repo itself?** Use `examples/before-chat-polluted.md` and `examples/source-chat-excerpt.md`.
- **In daily use, you don't have to type all 5 inputs**: omit reader, task, tier, Q4, or Q5 mode and **Step 0's Hard-Stop Gate** pauses immediately and asks all missing items in one short numbered list. Want to test the missing-input gate or the operational blocking guardrail? See [docs/verification-matrix.md](docs/verification-matrix.md) and [examples/blocking-migration-test.md](examples/blocking-migration-test.md).

---

## How It Works

```mermaid
flowchart TD
    A["Receive draft & optional sources"] --> B["Step 0: Hard-Stop Gate (check 5 inputs)"]
    B -->|"Any input missing"| B1["STOP: print numbered questions in visible text & wait"]
    B1 --> B
    B -->|"All 5 confirmed (or explicit defaults)"| C["Step 1–2: Read draft/sources, clean chat residue, carry-over terms & orphaned symbols"]
    C --> D{"Step 0 Q4 Mode?"}
    D -->|"1) Off"| F["Step 3: Local edits + fidelity, register & symbol check"]
    D -->|"2) Polish Only"| E2["Load humanize-plain-style.md (anti-defensive + de-AI, lock order)"]
    D -->|"3) Reshape Only"| E3["Load comprehension-and-examples.md (dependency order + labeled toy math)"]
    D -->|"4) Reshape + Polish"| E4["Load both guides (Reshape first, then Polish + Formal Register Guard)"]
    E2 --> F
    E3 --> F
    E4 --> F
    F --> G{"Execution tier?"}
    G -->|"Fast"| H["Freeze text + Minimal Review Kit (3–4 check questions)"]
    G -->|"Standard / Deep"| I["Step 4: Fresh context-isolated blind reader (transfer & register checks; snapshot >20k chars)"]
    I --> J{"Blocking gaps remain?"}
    J -->|"No (or Round 2 clear -> Freeze)"| Q5{"Step 0 Q5 = 2 (.docx)?"}
    J -->|"Yes, source-backed & <2 rounds"| C
    J -->|"Missing sources or 2 rounds hit"| L["Deliver as Draft with Blocking Gaps + focused questions"]
    Q5 -->|"1) Markdown / text only"| K["Step 5: Deliver frozen .reviewed.md + 5-item checklist (4-axis split)"]
    Q5 -->|"2) Built-in Word (.docx)"| W["Load docx-delivery.md -> export_docx.py --check-env -> .reviewed.docx + audit_docx.py + preview check"]
    H --> Q5
    W --> K
```

### Three Execution Tiers

| Tier | Best For | Reference Strategy | Blind Reader | Highest Reachable Status |
| --- | --- | --- | --- | --- |
| **`Fast`** | Quick notes, internal syncs | Final-draft round + targeted lookup | Skipped (emits Minimal Review Kit with 3–4 check questions) | `Self-Checked, Pending Independent Review` |
| **`Standard`** *(Recommended)* | Specs, reports, team docs | Final round baseline + targeted early-round lookup | 1 round (prefers faster/lighter model when supported); Round 2 only after fixing blockers | `Independently Reviewed` |
| **`Deep`** | Papers, major theories, external docs | Full read of all reference rounds | 1–2 rounds with peer high-reasoning model | `Independently Reviewed` |

---

## Verification & Compatibility Summary

Following **航道 Tao.S** conventions, we strictly separate **Maintainer Self-Tested**, **Publicly Verifiable Run Records**, and **Spec-Compatible (Untested)** hosts — full host-by-host breakdown (install paths, dates, models, isolation limits, and manual test suite T01–T18) lives in [docs/verification-matrix.md](docs/verification-matrix.md):

- **Verified on `v0.7.0` (Antigravity macOS, 2026-12-09)**: Verified across 7 isolated subagent runs (4 English + 3 Chinese) and multi-mode export checks (`T03, T08, T16, T17, T18`) — confirming Step 0's 5-question Hard Stop, `Q4=1 + Q5=1` zero-dependency isolation (`0` reference reads, `0` script runs), formal engineering register protection under mixed Q1 + `Q4=4` (`observation 0010`), post-freeze `en-standard` and `zh-standard` `.docx` export with `audit_docx.py --strict-margins` (`0` errors, `0` warnings) + `qlmanage` Page 1 preview inspection, and `validate-skill-bundle.py --pack` (`0` errors).
- **Verified on `v0.6.0` (Antigravity, 2026-11-30)**: Verified across 5 isolated subagent runs covering 10 test cases (`T02, T03, T05, T06, T07, T08, T12, T13, T14, T15`) — note `T05, T12, T13, T14` were checked on `v0.6.0` prior to adding Q5; `T04, T09, T10` remain un-rerun on `v0.7.0`.
- **Verified on `v0.5.0` (2026-11-27 / 2026-11-28)**: **Codex** (project discovery + Step 0 gate + full workflow), **Skills CLI (`npx skills` v1.9.1)** (`list`, `add`, `update`, `remove` in clean temp project), and **ChatGPT Web** (intake gate & 8,000-char cap) — `v0.7.0` re-verification pending on those hosts.
- **Spec-Compatible (Untested Directly by Maintainer)**: **Claude Code**, **Cursor**, **Gemini CLI**, **OpenCode** — pure Markdown core following the Agent Skills spec. Community test reports welcome!

For full methodology, isolation invariants, and how real-world blind tests shaped `v0.1.0 → v0.7.0`, see [docs/design-and-spec.md](docs/design-and-spec.md) and [CHANGELOG.md](CHANGELOG.md).

---

## Repository Structure

```text
standalone-doc-skill/
├── SKILL.md                              # Core skill loaded on trigger (v0.7.0)
├── references/
│   ├── humanize-plain-style.md           # On-demand Plain-Spoken + De-AI + Anti-Defensive guide
│   ├── comprehension-and-examples.md     # On-demand dependency-order, toy-example & static-table guide
│   └── docx-delivery.md                  # On-demand built-in Word (.docx) delivery & QA guide (Q5=2)
├── scripts/
│   ├── export_docx.py                    # Markdown -> formal plain-body .docx (zh-standard / en-standard)
│   └── audit_docx.py                     # Pure-stdlib OOXML structural & pagination auditor
├── examples/
│   ├── before-chat-polluted.md           # Synthetic chat-polluted draft input
│   ├── source-chat-excerpt.md            # Synthetic 2-round reference log
│   ├── after-standalone.md               # Illustrative expected output + 5-item checklist format
│   └── blocking-migration-test.md        # Blocking operational-task guardrail test case
├── docs/
│   ├── assets/
│   │   ├── hero-before-after.png         # Original English Before/After showcase visual
│   │   └── hero-before-after.zh-CN.png   # Original Chinese Before/After showcase visual
│   ├── design-and-spec.md                # Full methodology, invariants & credits
│   └── verification-matrix.md            # Host matrix, evidence boundaries & T01–T18 acceptance tests
├── CHANGELOG.md                          # Real-world iteration history (v0.1.0 -> v0.7.0)
├── README.md                             # English README (primary)
├── README.zh-CN.md                       # Chinese README (full parity)
└── LICENSE                               # MIT License
```

---

## License & Acknowledgments

- Licensed under the [MIT License](LICENSE). The repository `LICENSE` applies solely to original files in this repository.
- Methodologically inspired by [Anthropic `doc-coauthoring`](https://github.com/anthropics/skills/blob/main/skills/doc-coauthoring/SKILL.md) (independent reader testing), [`blader/humanizer`](https://github.com/blader/humanizer/blob/main/SKILL.md) (cluster-based de-AI rules), [`Kiterlin/anti-defensive-writing`](https://github.com/Kiterlin/anti-defensive-writing) (positive-scope framing & hedge cleanup), [`ELI5`](https://github.com/DreambigOu/ELI5/blob/main/skills/eli5/SKILL.md) (audience calibration), and [`writing-skills`](https://github.com/benjaminjackson/writing-skills/blob/main/documentation/skills/write/SKILL.md#3-what-never-gets-written) (conversational-residue cleanup). All rules here are independently authored and iteratively refined.
- Issues, cross-host verification reports, and PRs are welcome!

---

<table width="100%">
  <tr>
    <td align="left" valign="middle">
      <a href="https://github.com/Tao-of-Sailing">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/logo/logo-icon-inverse.svg" />
          <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/logo/logo-icon.svg" />
          <img alt="航道 Tao.S" src="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/logo/logo-icon.svg" width="26" align="absmiddle" />
        </picture>
      </a>
      &nbsp;<strong>航道 Tao.S</strong> · 顺风轻舵，自然而为。 · <em>Light on the helm, moving with the wind.</em>
    </td>
    <td align="right" valign="middle" width="210">
      <a href="https://github.com/Tao-of-Sailing">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/signature/signature-inverse.svg" />
          <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/signature/signature-primary.svg" />
          <img alt="Tao.S 航道签名" src="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/signature/signature-primary.svg" width="184" />
        </picture>
      </a>
    </td>
  </tr>
</table>
