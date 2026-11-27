# standalone-doc-skill

**Stop shipping chat-polluted AI docs.** Turn multi-turn AI conversation drafts into standalone deliverables that strangers can read, trust, and act on — verified by a fresh, context-isolated blind reader.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Agent_Skills-SKILL.md-10b981.svg)](https://agentskills.io/)
[![Version](https://img.shields.io/badge/version-0.5.0-6366f1.svg)](CHANGELOG.md)
[![Dependencies](https://img.shields.io/badge/runtime_dependencies-none-slate.svg)](#what-it-is-and-what-you-provide)

**English** | [简体中文](README.zh-CN.md)

---

![Before and After comparison showing how standalone-doc-skill turns a chat-polluted AI draft into a verified standalone deliverable](docs/assets/hero-before-after.png)

*100% original synthetic showcase authored for this repository (full runnable inputs & output in [examples/before-chat-polluted.md](examples/before-chat-polluted.md), [examples/source-chat-excerpt.md](examples/source-chat-excerpt.md), and [examples/after-standalone.md](examples/after-standalone.md)).*

---

## The Pain Point: Context Pollution

You co-write a design doc, report, or paper over 20 turns of AI chat. **To you, the final draft reads effortlessly** — because your brain fills in every decision from the past hour.

**To a colleague, advisor, or client who never saw your chat, it is full of invisible potholes:**

- **Chat residue**: *"Great point — updated per our discussion above!"* / *"Let me know if you want slides!"*
- **Chat-only codenames**: *"Option B outperforms Route R from earlier..."*
- **Cross-material carry-over terms**: unexplained terms inherited from a previous document the reader never received.
- **Orphaned symbols**: a variable like `β₀` introduced once inline from an abandoned derivation and never referenced again.
- **Dangling private references**: citations to unattached files like `draft_notes_v2.md`.
- **AI writing clichés**: *"isn't just X — marks a pivotal milestone in a robust, seamless, scalable paradigm"*.

Asking an AI to *"please polish this"* fixes grammar — **not context blindness**. Worse, a model that just read your whole chat shares your blind spots, or silently hallucinates plausible-sounding explanations to paper over missing sources.

---

## Why Not Just "Polish" or a Pure De-AI Prompt?

| Capability | Generic *"Polish This"* Prompt | Pure De-AI Style Tool (e.g. `humanizer`) | `standalone-doc-skill` |
| --- | --- | --- | --- |
| Strips conversational wrappers & AI clichés | Partially | **Yes** | **Yes** (optional cluster-based polish, off unless opted in) |
| Expands chat codenames & prior-doc carry-over terms from sources | Often guesses or skips | No | **Yes** (strictly source-grounded; pauses on missing core terms) |
| Catches orphaned symbols & dangling unattached files | Rarely | No | **Yes** (bidirectional audit + explicit backfill checklist) |
| Protects operational steps, formulas & scope caveats | Often drops caveats | Mostly | **Yes** (4 fidelity redlines + operational non-downgrade rule) |
| Stops before guessing reader, purpose, tier, or style | Usually jumps straight in | Usually jumps straight in | **Yes** (Step 0 Hard-Stop Gate printed verbatim in visible text) |
| Verifies standalone readability with **zero chat history** | No (self-blindness) | No | **Yes** (fresh context-isolated blind reader + truncation guard) |

---

## What It Is & What You Provide

`standalone-doc-skill` is a **pure Markdown Agent Skill** ([SKILL.md](SKILL.md) + on-demand [references/humanize-plain-style.md](references/humanize-plain-style.md)). It bundles **no executables, no external paid APIs, no MCP servers, and no host-specific plugins**.

| You Provide | What `standalone-doc-skill` Produces |
| --- | --- |
| An existing draft (Markdown, plain text, pasted chat draft, or non-editable PDF/PPT) | A non-destructive revised deliverable (`<name>.reviewed.<ext>`, or `<name>.reviewed.md` for PDF/PPT, or a clean copyable chat block) |
| Optional source materials (conversation logs, prior reference docs, notes) | Source-grounded definitions, carry-over term explanations, and cross-section symbol bridges — with zero fabrication |
| Answers to the 4 Step-0 intake inputs (reader, purpose, tier, polish toggle) | An honest 3-way **Delivery Status** (`Independently Reviewed`, `Self-Checked, Pending Independent Review`, or `Draft with Blocking Gaps`) + a **5-Item Verifiable Revision Checklist** outside the body |

**Honest Scope Notes:**
- **Zero extra runtime cost beyond your AI client**: no paid third-party APIs or local binaries are required; normal LLM token usage from your chosen AI host/account still applies.
- **Not a from-scratch writer or visual designer**: it reviews and revises existing drafts; for PDF/PPT drafts without editable source files, it outputs clean Markdown and explicitly flags original figures/layout for manual backfill.
- **Works in any language**: `SKILL.md` is authored in concise English with both English and Chinese trigger examples, and enforces outputting all questions, revisions, and checklists strictly in the user's and draft's language.

---

## Quickstart (30 Seconds)

### 1. Install into Your Coding Agent

Works identically across **Antigravity**, **Codex**, **Claude Code**, **Cursor**, **Gemini CLI**, and **OpenCode** (using your host's project or global skills directory, e.g. `.agents/skills/` or `.claude/skills/`):

**macOS / Linux (Bash / Zsh):**
```bash
# Project-level install (Antigravity / Codex / OpenCode / Agent Skills spec)
mkdir -p .agents/skills
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git .agents/skills/standalone-doc-skill

# Or Claude Code user-level install
mkdir -p ~/.claude/skills
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git ~/.claude/skills/standalone-doc-skill
```

**Windows (PowerShell):**
```powershell
# Project-level install (Antigravity / Codex / OpenCode / Agent Skills spec)
New-Item -ItemType Directory -Force -Path ".agents\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git ".agents\skills\standalone-doc-skill"

# Or Claude Code user-level install
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git "$HOME\.claude\skills\standalone-doc-skill"
```

> **Using ChatGPT or Claude Web UI (no CLI)?** Copy [SKILL.md](SKILL.md) directly into your Project Instructions or Custom GPT instructions (and attach [references/humanize-plain-style.md](references/humanize-plain-style.md) if you want optional polish). Because plain web chat cannot spawn isolated subagents, the skill gracefully degrades to emitting a ready-to-paste **Minimal Review Kit** (`Self-Checked, Pending Independent Review`) that you can drop into a fresh chat window.

### 2. Trigger with Natural Language (Universal Entry)

Start a fresh session (or run right at the end of the chat where you drafted the doc) and send:

```text
Please review and revise examples/before-chat-polluted.md using examples/source-chat-excerpt.md as reference material, so someone who never saw our chat can read and act on it independently.
```

*(On hosts that support explicit skill mentions such as Codex, you can optionally prefix with `$standalone-doc-skill`.)*

**What happens next (Step 0 Hard Stop):**
Because reader profile, reading purpose, execution tier, and polish mode were not specified, the agent **stops immediately** and asks all 4 missing items in one short visible numbered list — never silently guessing or prematurely rewriting your document.

---

## How It Works

```mermaid
flowchart TD
    A["Receive draft & optional sources"] --> B["Step 0: Hard-Stop Gate (check 4 inputs)"]
    B -->|"Any input missing"| B1["STOP: print numbered questions in visible text & wait"]
    B1 --> B
    B -->|"All 4 confirmed (or explicit defaults)"| C["Step 1–2: Read draft/sources, clean chat residue, carry-over terms & orphaned symbols"]
    C --> D{"Optional Polish enabled?"}
    D -->|"Yes"| E["Load references/humanize-plain-style.md (4 fidelity redlines)"]
    D -->|"No"| F["Step 3: Fidelity & symbol consistency check"]
    E --> F
    F --> G{"Execution tier?"}
    G -->|"Fast"| H["Deliver text + Minimal Review Kit (Pending Review)"]
    G -->|"Standard / Deep"| I["Step 4: Fresh context-isolated blind reader (snapshot fallback >20k chars)"]
    I --> J{"Blocking gaps remain?"}
    J -->|"No (or Round 2 clear -> Freeze)"| K["Step 5: Deliver frozen text + 5-item verifiable checklist"]
    J -->|"Yes, source-backed & <2 rounds"| C
    J -->|"Missing sources or 2 rounds hit"| L["Deliver as Draft with Blocking Gaps + focused questions"]
```

### Three Execution Tiers

| Tier | Best For | Reference Strategy | Blind Reader | Highest Status |
| --- | --- | --- | --- | --- |
| **`Fast`** | Quick notes, internal syncs | Final-draft round + targeted lookup | Skipped (emits Minimal Review Kit) | `Self-Checked, Pending Independent Review` |
| **`Standard`** *(Recommended)* | Specs, reports, team docs | Final round baseline + targeted early-round lookup | 1 round with lighter/faster model (e.g. `flash`); Round 2 only if blockers fixed | `Independently Reviewed` |
| **`Deep`** | Papers, major theories, external docs | Full read of all reference rounds | 1–2 rounds with peer high-reasoning model | `Independently Reviewed` |

---

## Honest Compatibility & Verification

We separate hosts **verified end-to-end** from hosts that are **specification-compatible** (see full details and clean-room verification steps in [docs/verification-matrix.md](docs/verification-matrix.md)):

- **Verified End-to-End**: **Antigravity** (soft isolation + transcript audit), **Codex** (auto-discovery + Step-0 hard stop + full review), **ChatGPT / Claude Web UI** (Step-0 hard stop & minimal review kit fallback).
- **Spec-Compatible (Community Reports Welcome)**: **Claude Code**, **Cursor**, **Gemini CLI**, **OpenCode** — pure Markdown following the Agent Skills spec with zero vendor lock-in.

For deep design details, isolation verification rules, and how real blind tests shaped `v0.1.0 → v0.5.0`, see [docs/design-and-spec.md](docs/design-and-spec.md) and [CHANGELOG.md](CHANGELOG.md).

---

## Repository Structure

```text
standalone-doc-skill/
├── SKILL.md                              # Core skill loaded on trigger (v0.5.0)
├── references/
│   └── humanize-plain-style.md           # Progressive-disclosure polish manual (loaded only if opted in)
├── examples/
│   ├── before-chat-polluted.md           # Synthetic chat-polluted input draft
│   ├── source-chat-excerpt.md            # Synthetic multi-turn reference log
│   └── after-standalone.md               # Expected standalone output + 5-item checklist
├── docs/
│   ├── assets/
│   │   └── hero-before-after.png         # Original Before/After showcase visual
│   ├── design-and-spec.md                # Full methodology, invariants & credits
│   └── verification-matrix.md            # Honest multi-agent & OS matrix + clean-room test guide
├── CHANGELOG.md                          # Real-world iteration history (v0.1.0 -> v0.5.0)
├── README.md                             # English README (primary)
├── README.zh-CN.md                       # Chinese README (full parity)
└── LICENSE                               # MIT License
```

---

## License & Acknowledgments

- Licensed under the [MIT License](LICENSE). The repository `LICENSE` applies solely to original files in this repository.
- Methodologically inspired by [Anthropic `doc-coauthoring`](https://github.com/anthropics/skills/blob/main/skills/doc-coauthoring/SKILL.md), [`blader/humanizer`](https://github.com/blader/humanizer/blob/main/SKILL.md), [`ELI5`](https://github.com/DreambigOu/ELI5/blob/main/skills/eli5/SKILL.md), and [`writing-skills`](https://github.com/benjaminjackson/writing-skills/blob/main/documentation/skills/write/SKILL.md#3-what-never-gets-written). All rules in this skill are independently authored and iteratively battle-tested.
- Built and refined with continuous real-session observation workflows; contributions, cross-host test reports, and edge-case PRs are welcome!
