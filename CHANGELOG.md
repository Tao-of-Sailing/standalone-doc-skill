# Changelog

All notable changes to `standalone-doc-skill` are documented in this file. Every structural guardrail below was earned from real blind tests on multi-turn drafts and long technical documents rather than theoretical prompt tuning.

## [0.5.0] — 2026-11-27

### Added
- **Step 0 Hard-Stop Confirmation Gate**: moved the 4-input check (`Target Reader Profile`, `Reading Purpose`, `Execution Tier`, `Expression Polish`) to the very top of `SKILL.md` with an explicit hard stop. Prevents single-turn chat hosts from silently applying defaults and jumping straight into rewriting, while capping external file inspection before confirmation to a light skim of the title/opening/TOC.
- **Visible-Text Invariant**: requires all missing numbered intake questions to be printed verbatim in visible reply text (even when a host offers interactive UI picker widgets), eliminating empty-colon turns when widget calls drop.
- **Long-Document Anti-Truncation Protocol**: moved all blind-reader review instructions *before* `{candidate_body_or_snapshot_path}`, added an automatic snapshot-file fallback above ~20,000 characters, and added explicit prompt-truncation verification to behavioral isolation checks.
- **English-Primary Open-Source Packaging**: unified `SKILL.md` and `references/humanize-plain-style.md` into concise English with built-in English + Chinese chat-residue and de-AI trigger examples, strict output-language mirroring, and MIT licensing under the `standalone-doc-skill` name.

## [0.4.0] — 2026-11-27

### Added
- **Equal-Weight 4-Item Intake List**: promoted target reader profile and reading purpose out of parenthetical prose into equal numbered items alongside tier and polish, preventing non-primary hosts from omitting them.
- **Bidirectional Orphaned Symbol & Carry-Over Term Audits**: added explicit checks in both the main agent cleanup rules and the blind reader prompt for vestigial one-off symbols (strip if source-confirmed abandoned and record in checklist; ask if uncertain) and unexplained terms inherited from preceding documents.
- **Open Research Question Boundary**: separated inherent open research/formalization questions of a draft framework from context pollution so they file into optional suggestions without triggering redundant pause rounds.
- **Round-2 Freeze Rule**: after Round 2 clears all blocking gaps, freezes the reviewed body and records minor non-blocking tweaks in the external checklist instead of making unreviewed post-cap edits that downgrade the delivery status.
- **Output Language Consistency**: enforced matching user/draft language across intake prompts, clarifying questions, and delivery checklists.

## [0.3.0] — 2026-11-27

### Added
- **Three Execution Tiers (`Fast` / `Standard` / `Deep`)**: introduced targeted early-round search and faster/lighter blind-reader model selection (`flash`) in `Standard` tier, cutting end-to-end latency on a 14-page PDF + 5,500-line chat log by >50% while preserving blind-review quality.
- **Optional "Plain-Spoken + De-AI" Polish (`references/humanize-plain-style.md`)**: progressive-disclosure style guide combining direct plain-spoken pacing with cluster-based anti-AI-slop rules (inspired by `blader/humanizer`) behind 4 strict fidelity redlines (Zero Fabrication, Zero Boundary Loss, Zero Precision Drop, Professional Restraint).
- **Peripheral Sourceless Term Handling**: allows cleanly removing incidental sourceless terms referring to unattached private notes while mandating an explicit backfill reminder in the post-delivery checklist; missing core concepts still pause and ask.

## [0.2.1] — 2026-11-27

### Fixed
- **Operational-Task Non-Downgrade Guardrail**: caught a regression in blind testing where missing executable steps or verification criteria in operational/migration tasks were downgraded to optional suggestions; explicitly locked operational gaps as blocking defects in both Step 1 and Step 4.

## [0.2.0] — 2026-11-27

### Added
- **Soft Isolation + Behavioral Verification**: added transcript/tool-log auditing (`0` unauthorized read/search calls + clean workspace rule check) for hosts that cannot hard-disable read-only tools on subagents.
- **Non-Editable PDF/PPT Default Output & Layout Transcription Preamble**: defaults to `<original-name>.reviewed.md`, preserves embedded hyperlinks, and notifies blind readers when figures are transcribed as Mermaid/Markdown to avoid false positives.
- **5-Item Verifiable Revision Checklist & Severity Grading**: split findings into blocking gaps vs. optional suggestions and standardized delivery audit reporting.
- **Return-Channel Compatibility**: fixed a conflict where forbidding "all tools" blocked subagent message-return tools.

## [0.1.0] — 2026-11-26

### Added
- Initial minimal `SKILL.md` for cleaning conversational residue, checking source fidelity, and running a clean-context blind reader test.
