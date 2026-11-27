# Cross-Platform & Multi-Agent Verification Matrix

We separate environments that have been **verified end-to-end in real blind tests** from environments that are **specification-compatible** (untested directly by the maintainer; community test reports welcome via GitHub Issues/PRs).

## 1. Agent & Host Compatibility Matrix

| Host / Runtime | Verification Status | Blind Reader Isolation Mode | Notes |
| --- | --- | --- | --- |
| **Antigravity** | **Verified End-to-End** | Soft Isolation + Behavioral Verification (transcript audit: 0 unauthorized reads, 0 truncation) | Tested across 14-page PDF + 5,500-line multi-turn chat log; verified Step-0 hard stop, `Standard` (`flash`) & `Deep` tiers, optional polish, orphan-symbol cleanup, Round-2 freeze, and >20k snapshot fallback design. |
| **Codex (CLI / IDE)** | **Verified End-to-End** | Native clean subagent or minimal review kit fallback (depends on local agent config) | Verified auto-discovery under `.agents/skills/`, explicit `$standalone-doc-skill` & natural-language triggering, Step-0 hard stop, and full delivery workflow. |
| **ChatGPT / Claude Web UI** | **Verified (Intake & Fallback)** | No subagents → honestly emits Minimal Review Kit (`Self-Checked, Pending Independent Review`) | Paste `SKILL.md` into Project Instructions / Custom GPT; Step-0 hard stop was specifically strengthened after single-turn GPT runs bypassed softer intake wording. |
| **Claude Code** | **Spec-Compatible (Untested by Maintainer)** | Supports isolated subagents via `Task` / clean-context subagent | Follows standard `.claude/skills/<name>/SKILL.md` layout and Agent Skills frontmatter spec. |
| **Cursor** | **Spec-Compatible (Untested by Maintainer)** | Workspace skill rules / manual review kit fallback | Standard `SKILL.md` + `references/` progressive-disclosure structure. |
| **Gemini CLI / OpenCode** | **Spec-Compatible (Untested by Maintainer)** | Depends on runtime subagent support; degrades gracefully to Minimal Review Kit | Zero host-specific hooks, binaries, or MCP dependencies. |

## 2. Operating System Matrix

Because `standalone-doc-skill` consists purely of portable Markdown (`SKILL.md` + `references/humanize-plain-style.md`) with zero native binaries or shell scripts required at runtime:

| OS | Verification Status | Install Commands Provided |
| --- | --- | --- |
| **macOS** | **Verified End-to-End** | Bash / Zsh |
| **Linux** | **Spec-Compatible (Pure Markdown)** | Bash / Zsh |
| **Windows** | **Spec-Compatible (Pure Markdown)** | PowerShell |

## 3. Clean-Room Verification Procedure

To verify the skill yourself from scratch on the bundled synthetic example:

1. Install the repository into your agent's skills directory (see Quickstart in [README.md](../README.md)).
2. Open a **fresh session** and send a minimal prompt without specifying reader, purpose, tier, or polish:
   ```text
   Please review and revise examples/before-chat-polluted.md using examples/source-chat-excerpt.md as reference material, so someone who never saw our chat can read and act on it independently.
   ```
3. **Expected behaviors**:
   - **Turn 1 (Step 0 Hard Stop)**: The agent stops immediately without rewriting the doc and prints a visible numbered list asking all 4 missing inputs (`Target Reader Profile`, `Reading Purpose`, `Execution Tier`, `Expression Polish`) in your language.
   - **After you reply** (e.g., *"Backend engineers; approve & verify the rollout; Standard tier; enable polish"*):
     - Removes conversational opener/sign-off and old-draft chatter.
     - Expands `Option B` and `Route R` from `source-chat-excerpt.md`.
     - Defines `Quiet Window` inline (`02:00–02:05 UTC`, burst cap doubled to 480).
     - Strips orphaned symbol `β₀` while keeping `120 requests/minute`, and lists `β₀` in the checklist.
     - Removes dangling reference `draft_notes_v2.md` and prints an explicit backfill reminder in the checklist.
     - Cleans clustered AI clichés while keeping HTTP `429` + `Retry-After` verification criterion intact.
     - Runs an isolated blind reader (or outputs a minimal review kit if subagents are unavailable) and prints the 5-item checklist.
