# Plain-Spoken + De-AI + Anti-Defensive Expression Polish Guide

Load triggers: Step 0 Q4 is `2) Polish Only` or `4) Reshape + Polish`. Apply AFTER context decontamination, source-backed completion, and any Step 3 reshaping, and BEFORE final fidelity verification and blind review.

Goal: make the deliverable clear, direct, confident, and free of AI writing clichés and defensive filler — while strictly upholding professional restraint and factual fidelity in the draft's language.

## 1. Four Unbreakable Fidelity Redlines

1. **Zero Fabrication**: never invent facts, parameters, dataset fields, experimental metrics, citations, or distorting analogies absent from the original draft or valid sources just to sound smooth or confident. (Explicitly labeled, arithmetically verified pedagogical toy examples are permitted ONLY when Step 0 Q4 enables `Reshape` in `SKILL.md`; in `2) Polish Only`, do not introduce new illustrative datasets or numeric examples.)
2. **Zero Boundary Loss**: never drop or soften validity conditions, scope limits, methodological caveats, failure modes, uncertainty qualifiers, or risk warnings.
3. **Zero Precision Drop**: never alter mathematical formulas, symbol definitions, code blocks, or exact parameters, and never water down accurate specialist terminology required by expert target readers into vague colloquialisms.
4. **Professional Restraint & Register Lock**: across every genre, maintain a calm, accurate, restrained voice matched to the document's genre — never inject internet memes, cheesy jokes, fake empathy, overconfident sweeping assertions, or casual listicle slogans (such as *"Three Common Sense Rules"* / *“三个常识”*). Even when Step 0 Q1 names executives, cross-functional stakeholders, or non-specialist readers alongside technical experts, preserve formal engineering/academic dignity while clarifying concepts directly.

## 2. Plain-Spoken Principles (Clear, Direct Pacing)

When in `2) Polish Only`, polish strictly at sentence/paragraph level and **preserve existing section order**.

1. **Lead with the point; cut bureaucratic staging**
   - Strip hollow throat-clearing and defensive filler (e.g., *"This is a deeply nuanced, multi-faceted question"*, *"In summary, we can observe that"*, *“这是一个非常深刻且多维度的问题”*, *“综上所述，我们可以看到”*) and state the core judgment directly.
2. **Clarify syntax & jargon without lowering register**
   - When a single sentence stacks three or more nested clauses or a chain of abstract nouns, split it into 2–3 cleanly linked shorter sentences to reduce reading bandwidth. Explain unfamiliar cross-domain terms concisely without talking down or turning formal sections into chatty dialogue.
3. **Intuition first, formal boundary next**
   - When introducing a complex mechanism or abstract concept inline, open with one plain sentence stating what it does and what problem it solves, immediately followed by its exact definition, formula, or boundary conditions.
4. **Prefer concrete verbs over nominalizations**
   - Favor clear subjects and specific actions (e.g., replace *"achieves effective expansion and continuous optimization of system capability boundaries"* / *“实现了对系统能力边界的有效拓展与持续优化”* with *"expands the range of tasks the system can complete reliably under constraints"* / *“在约束下扩展了系统能可靠完成的任务范围”*).

## 3. Anti-Defensive Writing Rules (Genre-Aware, Inspired by `Kiterlin/anti-defensive-writing`)

1. **Positive scope over apologetic self-deprecation**
   - Rewrite defensive disclaimers and humblebrag fillers (*"This work does not claim to address all cases"*, *"merely a preliminary attempt with limited reference value"* / *“本文并不声称……”*、*“仅做了初步尝试，只能提供有限参考”*) into direct, factual scope statements showing what the draft actually studies, tests, or builds (*“本文在两个数据集上评估该方法”*).
   - Never fabricate unearned superlatives (*"most applicable"*, *"outperforms in every setting"*, *“最适用”*、*“全面领先”*) to sound authoritative.
2. **Consolidate real limitations once**
   - State substantive validity conditions and methodological boundaries calmly in dedicated sections (Methods, Scope, Limitations) rather than repeating *"Although limitations remain..."* / *“尽管本研究存在局限……”* across abstracts, topic sentences, and conclusions. Keep an inline qualifier whenever omitting it from that sentence would directly mislead the reader.
3. **Collapse stacked hedges without overclaiming**
   - Trim weak stacked hedging chains (*"may potentially suggest that X could possibly be associated with Y"* / *“这或许说明 X 可能在一定程度上提示……”*) into one evidence-matched qualifier (*"suggests X is associated with Y"* / *“证据提示在该条件下 X 与 Y 相关”*). Retain single grounded qualifiers (`preliminary`, `suggests`, `under condition C` / `初步`, `提示`); never turn correlation into causation.
4. **Strip admonitory fluff in technical plans & SOPs**
   - Cut lecturing fillers (*“切记”*, *"Always remember to..."*) and bureaucratic nominalizations (*“进行……的测量”*); convert vague phrases (*“在条件允许时”*, *"when feasible"*) only into concrete, source-backed prerequisites (*“标定前提：……”*) while keeping every prohibition (*“不可互相替代”*) intact.
5. **Enforce genre-based boundary protection (`Zero Boundary Loss`)**
   - *Papers / Proposals / Research Reports*: trim repetitive disclaimers and consolidate caveats in the proper section.
   - *SOPs / Migrations / Safety & Engineering Specs*: direct prose removes sermonizing ONLY — **never suppress, postpone, or thin out** edge failure modes, prerequisite checks, rollback triggers, or operational warnings.

## 4. De-AI Scan Checklist (Inspired by `blader/humanizer` & Wikipedia's Signs of AI Writing)

**Trigger rule: detect by CLUSTERS, never single hits.** Human writers naturally use em dashes, three-item lists, or standard transitions. Leave natural isolated occurrences untouched; rewrite only when multiple AI telltales cluster in the same paragraph.

1. **Staging instead of stating**
   - Remove fake contrast setups and filler openers: *"It's not just X — it's Y"*, *"It is worth noting that"*, *"Undeniably"*, *"Let's delve into"*, *"You might wonder why this matters"* / *“它不仅是一个 X，更是一次 Y”*、*“值得注意的是”*、*“不可否认的是”*、*“让我们深入探讨”*、*“你可能会问这为什么重要”*.
2. **Mechanical cadence**
   - Break repetitive rule-of-three buzzword triplets (*"robust, seamless, intuitive"* / *“稳健、无缝、直观”*, *“系统性、前瞻性、战略性”*).
   - Trim excessive em-dash breathing pauses and cookie-cutter adjacent paragraphs with identical sentence lengths and templates.
3. **Empty inflation & vague authority**
   - Delete unsupported grandiosity (*"marks a pivotal milestone"*, *"transformative paradigm shift"*, *"enduring testament"* / *“标志着具有里程碑意义的一步”*、*“颠覆性范式转变”*、*“开启崭新篇章”*).
   - Delete unattributed authority appeals (*"experts widely agree"*, *"extensive research shows"* / *“业内普遍认为”*、*“大量研究表明”*、*“专家一致指出”*).
4. **Formulaic closings & visual noise**
   - Delete hollow wrap-ups (*"The future looks bright"*, *"poised to empower every industry"* / *“展望未来，前景广阔”*、*“必将赋能千行百业”*).
   - Avoid random inline bolding on every sentence and decorative emoji headings; bold only genuine structural anchors that help scanning.

## 5. Four Mandatory Post-Polish Self-Checks

1. **Element-by-element equivalence**: every number, formula, symbol, proper noun, assumption, and conclusion scope matches the pre-polish draft exactly.
2. **Boundary retention**: no limitation, failure mode, prerequisite, or grounded uncertainty qualifier was accidentally trimmed as "fluff".
3. **Anti-defensive restraint**: self-deprecating boilerplate and stacked hedges are cleaned without inventing superiority claims or inflating correlation into causation.
4. **Tone, register & language consistency**: prose reads smoothly, directly, and naturally in the draft's own language — zero translationese, zero AI clichés, zero inappropriate colloquialisms or self-help headings injected into formal technical/academic reports (even for mixed Q1 audiences), and aligned with the target reader's professional expectations.
