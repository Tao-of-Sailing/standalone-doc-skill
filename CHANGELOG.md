# Changelog

All notable changes to `standalone-doc-skill` are documented here. Every guardrail below came from observed failure modes in maintainer blind tests on multi-turn drafts and long technical manuscripts.

## [0.6.0] — 2026-11-30

### Added
- **Four Orthogonal Q4 Modes (Decoupling Structure & Tone)**: upgraded Step 0 Question 4 into `1) Off`, `2) Polish Only`, `3) Reshape Only`, and `4) Reshape + Polish` (keeping Step 0 at 4 items with safe fallback mapping: explicit defaults stay `Standard + Off`; plain `"enable polish"` maps to `Polish Only`).
- **Comprehension Reshaping & Conservative Teaching Examples (`references/comprehension-and-examples.md`)**: new on-demand guide loaded only in `Reshape` modes, establishing dependency-order restructuring (output anchor & intuitive bridges first), physical 4-role content separation, three-gate conservative labeled toy examples with mandatory line-by-line arithmetic and causality checks, purposeful diagram anchors, and static Markdown table fallbacks.
- **Genre-Aware Anti-Defensive Writing (`references/humanize-plain-style.md`)**: integrated 5 rules (inspired by `Kiterlin/anti-defensive-writing`) converting apologetic self-deprecation into grounded scope claims, consolidating repeated limitations, collapsing stacked hedges without turning correlation into causation, removing Chinese SOP admonitory fluff, and guarding SOP/migration failure boundaries against omission.
- **Comprehension-Transfer Blind Checks & Split Audit Reporting**: added 1–2 counterfactual/disambiguation checks to Step 4's blind-reader prompt for design/math tasks, added 3–4 answer-free comprehension check questions to the `Fast`/fallback Minimal Review Kit, and split Step 5's checklist across `Fidelity`, `Comprehension`, and `Visual & Static Export`.

### Changed
- Narrowed `Zero Fabrication` wording in `references/humanize-plain-style.md` so banning fabricated facts/metrics/citations cleanly distinguishes explicitly labeled hypothetical teaching examples allowed exclusively in Step 3 `Reshape` modes.

## [0.5.0] — 2026-11-27

### Added
- **Step 0 Hard-Stop Confirmation Gate**: moved the 4-input check (`Target Reader Profile`, `Reading Purpose`, `Execution Tier`, `Expression Polish`) to the top of `SKILL.md` with an explicit hard stop. Prevents single-turn chat hosts from silently applying defaults and jumping straight into rewriting, while limiting external file inspection before confirmation to a light skim of title/opening/TOC.
- **Visible-Text Invariant**: requires all missing numbered intake questions to appear verbatim in visible reply text (even when a host offers interactive picker widgets), preventing empty-colon turns when widget calls drop.
- **Long-Document Anti-Truncation Strategy**: moved all blind-reader review instructions *before* `{candidate_body_or_snapshot_path}`, added a ~20,000-character threshold heuristic to switch to a single designated snapshot file path (noting exact prompt limits vary by host), and added prompt-truncation verification to behavioral isolation checks.
- **English-Primary Open-Source Packaging**: authored concise English `SKILL.md` and `references/humanize-plain-style.md` with built-in English + Chinese chat-residue and de-AI examples, strict output-language mirroring, MIT licensing, bilingual READMEs, and original synthetic examples.

## [0.4.0] — 2026-11-27

### Added
- **Equal-Weight 4-Item Intake List**: promoted target reader profile and reading purpose out of parenthetical prose into equal numbered items alongside tier and polish, preventing non-primary hosts from omitting them.
- **Bidirectional Orphaned Symbol & Carry-Over Term Audits**: added explicit checks in both the main agent cleanup rules and the blind reader prompt for vestigial one-off symbols (strip if source-confirmed abandoned and record in checklist; ask if uncertain) and unexplained terms inherited from preceding documents.
- **Open Research Question Boundary**: separated inherent open research/formalization questions of a draft framework from context pollution so they file into optional suggestions without triggering redundant pause rounds.
- **Round-2 Freeze Rule**: after Round 2 clears all blocking gaps, freezes the reviewed body and records minor non-blocking tweaks in the external checklist instead of making unreviewed post-cap edits that downgrade the delivery status.
- **Output Language Consistency**: enforced matching user/draft language across intake prompts, clarifying questions, and delivery checklists.

## [0.3.0] — 2026-11-27

### Added
- **Three Execution Tiers (`Fast` / `Standard` / `Deep`)**: introduced targeted early-round lookup and optional faster/lighter blind-reader model selection (`flash`) in `Standard` tier. *(Single internal maintainer observation on one 14-page PDF + 5,500-line chat log in Antigravity: wall-clock run time moved from ~28 min in `Deep` to ~13 min in `Standard` with `flash` reader; actual speedup varies by document length, host, and model.)*
- **Optional "Plain-Spoken + De-AI" Polish (`references/humanize-plain-style.md`)**: progressive-disclosure style guide combining direct plain-spoken pacing with cluster-based anti-AI-slop rules (inspired by `blader/humanizer`) behind 4 strict fidelity redlines.
- **Peripheral Sourceless Term Handling**: allows cleanly removing incidental sourceless terms referring to unattached private notes while mandating an explicit backfill reminder in the post-delivery checklist; missing core concepts still pause and ask.

## [0.2.1] — 2026-11-27

### Fixed
- **Operational-Task Non-Downgrade Guardrail**: fixed a blind-test regression where missing executable steps or verification criteria in operational/migration tasks were downgraded to optional suggestions; explicitly locked operational gaps as blocking defects in both Step 1 and Step 4.

## [0.2.0] — 2026-11-27

### Added
- **Soft Isolation + Behavioral Verification**: added transcript/tool-log auditing (`0` unauthorized read/search calls + clean workspace rule check) for hosts that cannot hard-disable read-only tools on subagents.
- **Non-Editable PDF/PPT Default Output & Layout Transcription Preamble**: defaults to `<original-name>.reviewed.md`, preserves embedded hyperlinks, and notifies blind readers when figures are transcribed as Mermaid/Markdown to avoid false positives.
- **5-Item Verifiable Revision Checklist & Severity Grading**: split findings into blocking gaps vs. optional suggestions and standardized delivery audit reporting.
- **Return-Channel Compatibility**: fixed a conflict where forbidding "all tools" blocked subagent message-return channels.

## [0.1.0] — 2026-11-26

### Added
- Initial minimal `SKILL.md` for cleaning conversational residue, checking source fidelity, and running a clean-context blind reader test.
