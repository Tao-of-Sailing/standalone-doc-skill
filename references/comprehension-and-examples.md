# Comprehension Reshaping, Teaching Examples & Static Fallback Guide

Load triggers: Step 0 Q4 is `3) Reshape Only` or `4) Reshape + Polish`. Read in Step 3 BEFORE restructuring sections, adding labeled teaching examples, or formatting diagram/static-table fallbacks. Do NOT read or apply when Step 0 Q4 is `1) Off` or `2) Polish Only`.

Goal: make conceptually dense technical drafts (mathematics, optimization, coupled algorithms, state transitions) genuinely understandable to readers unfamiliar with those subdomains — without violating factual equivalence, temporal causality, or tone choice.

## 1. Non-Negotiable Restructuring & Labeling Guardrails

1. **100% Mechanism, Causal & Boundary Equivalence**:
   - Reshaping changes **pedagogical presentation order**, never execution dependencies, data-flow timing, parameter values, formulas, scope limits, or operational risks.
   - Never violate temporal or information boundaries (for example, never leak future observations into inference-time steps to simplify an explanation).
2. **Respect Tone Independence (`3) Reshape Only` vs. `4) Reshape + Polish`)**:
   - In `3) Reshape Only`, retain the author's formal academic or engineering register and exact specialist terms while clarifying dependencies and flow. Do NOT apply conversational or plain-spoken expression polish unless `4) Reshape + Polish` is also enabled in Step 0 Q4 of `SKILL.md`.
   - Even when `4) Reshape + Polish` is enabled and Step 0 Q1 includes leaders or non-specialist readers, keep structural transitions and `[Conceptual Bridge]` labels concise, calm, and formal — never casual chat banter or self-help clichés.
   - Only run plain-spoken + de-AI + anti-defensive polish when `4) Reshape + Polish` is explicitly active.
3. **Physical Four-Role Content Separation**:
   - Never blend empirical facts, intuitive paraphrases, fabricated toy scenarios, and critical extensions inside one seamless narrative block. Keep these four roles visually distinguishable and explicitly labeled:
     - **Original Mechanics & Formal Expressions**: verbatim equations, algorithms, constraints, and validated results from the draft/sources.
     - **Intuitive Bridge Statements**: high-level verbal or structural summaries paired *alongside* formal math (e.g., labeled `[Conceptual Bridge]`: *"Final Prediction = Frozen Base Forecast + Weighted Residual Correction"*) — never substituting for or altering the formal equation.
     - **Teaching Toy Examples**: tiny hypothetical worked walkthroughs, explicitly labeled (`[Illustrative Toy Example — Hypothetical Numbers]`), strictly isolated from real dataset claims or benchmark metrics.
     - **Limitations, Open Questions & Proposed Extensions**: placed in a separate closing boundary/discussion section so core comprehension flows cleanly without hiding caveats or conflating future proposals with implemented scope.

## 2. Dependency-Order Restructuring Protocol

When a draft reflects author or code chronology (such as listing helper submodules and config flags across dozens of lines before showing the main output equation), re-sequence the explanation into reader dependency order:

1. **Open with the Target Output & Problem Anchor**: state in 1–2 sentences what artifact, quantity, or decision the system ultimately outputs and why a naive baseline falls short; pair an intuitive bridge equation/summary with the main formal object early.
2. **Define Just-In-Time (Never Dump Cold Dictionaries)**: introduce each symbol, subscript, and component immediately *before* the step or formula that uses it, rather than front-loading an unmotivated glossary or leaving symbols hanging until the end.
3. **Walk the Progressive Mechanics Loop**:
   - Concrete single step / baseline output -> why naive handling fails under the target constraint -> how the new mechanism fixes it -> exact formal equations and validity bounds.
4. **Distinguish Variable Roles Explicitly**: prevent silent conflation between *observed runtime inputs*, *tunable/learned parameters*, *frozen baseline components*, and *final outputs*, and between *offline calibration/training* and *online inference*.

## 3. Conservative Teaching Toy-Example Protocol

**Three-Gate Trigger (ALL 3 must hold; otherwise do NOT invent numeric toy examples)**:
1. The agreed reading task (`Q2`) centers on *understanding principles, design rationale, or mathematical mechanisms* (never inject invented numbers into policy specs, changelogs, or verbatim contract docs).
2. The draft contains abstract optimization objectives, coupled multi-stage equations, or non-obvious state transitions.
3. Neither the draft nor valid sources already contain a connected end-to-end worked example tracing inputs to outputs.

**Construction & Verification Checklist (Mandatory when all 3 gates fire)**:
- **Minimal End-to-End Scope**: use 4–5 small numbers or 1–2 discrete states carried continuously through every step so one thread builds intuition across the whole mechanism.
- **Temporal & Causal Fidelity**: derive every toy quantity strictly from information legally available at that step in the real system.
- **Zero Generalization Overclaim**: mark explicitly as a tiny illustrative scenario; never cite toy numerical behavior as proof of real-world optimality or universal law.
- **Line-by-Line Arithmetic Self-Check**: compute and double-check every difference, weight, loss value, and extreme/degenerate case explicitly before freezing — unverified toy math is a blocking defect.

## 4. Purposeful Visuals & Static Fallback Rule

1. **Justified Diagrams Only**: add a diagram (such as a Mermaid flowchart or dependency graph) only when prose hides branching, state feedback, or component order. Precede every diagram with a single 10–15 word plain anchor stating what relationship it shows, and quote node labels containing parentheses, colons, or brackets.
2. **Static Data-Table Fallback**: whenever the deliverable contains multi-node diagrams, comparative matrices, or interactive artifacts/exports (such as HTML widgets or scripts), include a concise **static Markdown summary table** listing key states, inputs/outputs, parameters, or branch conditions so static Markdown/GitHub/PDF readers retain all essential decision logic without opening dynamic views.
