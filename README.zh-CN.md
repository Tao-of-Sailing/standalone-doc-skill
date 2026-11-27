# standalone-doc-skill

**别把沾满聊天痕迹的 AI 草稿发给别人。** 把多轮 AI 对话产出的草稿修订成陌生人也能独立读懂、敢照着执行的交付文档，并派出**完全没看过聊天记录的独立盲审读者**真实把关。

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Agent_Skills-SKILL.md-10b981.svg)](https://agentskills.io/)
[![Version](https://img.shields.io/badge/version-0.5.0-6366f1.svg)](CHANGELOG.md)
[![Dependencies](https://img.shields.io/badge/runtime_dependencies-none-slate.svg)](#它是什么以及你需要提供什么)

[English](README.md) | **简体中文**

---

![Before and After 对比图：展示 standalone-doc-skill 如何将沾满聊天残留的 AI 草稿转化为通过独立盲审的交付文档](docs/assets/hero-before-after.png)

*上图为本仓库 100% 原创合成演示样例（完整可试跑输入与输出见 [examples/before-chat-polluted.md](examples/before-chat-polluted.md)、[examples/source-chat-excerpt.md](examples/source-chat-excerpt.md) 与 [examples/after-standalone.md](examples/after-standalone.md)）。*

---

## 核心痛点：上下文污染（Context Pollution）

和 AI 聊了 20 轮共同打磨出一份方案、报告或论文草稿。**你自己读起来行云流水**——因为你的大脑自动补齐了过去一小时里讨论过的所有背景。

**但发给没参与聊天的同事、导师或客户，文档里其实埋满了隐形暗坑：**

- **聊天残留**：*“你说得对，已按刚才讨论修改！”* / *“如果需要我还可以帮你做成 PPT！”*
- **聊天专属代号**：*“相比前面讨论的路线 R，方案 B 延迟更低……”*
- **前序材料延续词**：承接上一份文档或前序阶段带入的内部术语，新读者手里根本没有那份前序材料。
- **孤儿符号**：某处顺带定义一次的旧变量（如 `β₀`），后文公式从未再出现，甚至与后面的符号撞名。
- **悬空私有引用**：引用了未随附的私人文件（如 `draft_notes_v2.md`）。
- **AI 套话扎堆**：*“这不仅是一次升级，更标志着构建稳健、无缝、可扩展范式的里程碑一步。”*

普通的一句*“帮我润色一下”*只能修语病，**修不了上下文盲区**——而且刚陪你聊完的 AI 和你共享同一份记忆，它根本看不出陌生人哪里会卡壳，甚至会靠脑补编造“听起来很合理”的解释去填补来源空缺。

---

## 它和“普通润色”或纯去 AI 味工具有何不同？

| 能力维度 | 普通提示词“帮我润色” | 纯去 AI 味工具（如 `humanizer`） | `standalone-doc-skill` |
| --- | --- | --- | --- |
| 清理聊天套话与 AI 腔 | 部分清理 | **擅长** | **支持**（可选“说人话 + 去 AI 味”按簇润色，默认不开启） |
| 依来源展开聊天代号与前序材料延续词 | 易跳过或靠猜 | 不覆盖 | **核心能力**（严守来源补全，核心缺失必须暂停提问） |
| 排查孤儿符号与未随附私人文件引用 | 极易漏检 | 不覆盖 | **核心能力**（主 Agent + 独立读者双向排查 + 清单显式提醒） |
| 严守操作步骤、公式与适用边界不丢 | 常把限制当废话删掉 | 较谨慎 | **四条保真红线 + 操作类任务严禁降级护栏** |
| 未明确读者、用途、档位、润色前先停下确认 | 常直接开改 | 常直接开改 | **第 0 步硬停止门禁**（缺失项必须完整印在可见正文里） |
| **无历史上下文独立盲审**真实把关 | 无（同上下文盲区） | 无 | **支持**（全新隔离子读者 + 超长文防截断快照回退） |

---

## 它是什么，以及你需要提供什么

`standalone-doc-skill` 是一个**纯 Markdown 编写的跨平台 Agent Skill**（[SKILL.md](SKILL.md) + 按需加载的 [references/humanize-plain-style.md](references/humanize-plain-style.md)），**不打包任何二进制可执行文件、不依赖付费外部 API、不依赖 MCP 服务器或特定宿主插件**。

| 你提供 | `standalone-doc-skill` 交付 |
| --- | --- |
| 已有草稿（Markdown、纯文本、对话内粘贴草稿，或不可原地编辑的 PDF/PPT） | 无损另存的独立修订正文（`<原名>.reviewed.<扩展名>`；PDF/PPT 默认输出 `<原名>.reviewed.md`；聊天草稿输出可整段复制的正文块） |
| 可选参考资料（多轮对话记录、前序文档、笔记） | 有据可查的上下文补全、前序术语行内解释与跨节符号桥接（零编造） |
| 第 0 步 4 项前置确认（目标读者、阅读任务、执行档位、是否润色） | 正文之外诚实标明三选一**交付状态**（`已完成独立审查` / `已自检，待独立审查` / `存在关键缺口的草稿`）+ **5 项修改可核对清单** |

**诚实边界说明：**
- **无额外工具费，但遵循你的 AI 客户端自身额度**：本技能不调用任何第三方付费接口；运行消耗取决于你所用的 AI 客户端与模型额度。
- **不接管从零创作与纯视觉排版**：仅针对已有草稿做交付前审查与修订；面对无源文件的 PDF/PPT，输出完整 Markdown 并在正文外提示原图表与版式需人工回填。
- **天然适配中英文文档**：核心 [SKILL.md](SKILL.md) 采用简洁英文编写并内置中英双语高频残留与去 AI 味例词，强约束**全程提问、正文修订与交付清单严格跟随用户及原稿的语言**（审中文稿全程输出地道中文，审英文稿全程输出地道英文）。

---

## 30 秒快速上手

### 1. 安装到你的 AI 编程/办公 Agent

同一份仓库无缝兼容 **Antigravity**、**Codex**、**Claude Code**、**Cursor**、**Gemini CLI** 与 **OpenCode**（放入对应宿主的 `.agents/skills/` 或 `.claude/skills/` 即可）：

**macOS / Linux（Bash / Zsh）：**
```bash
# 项目级安装（Antigravity / Codex / OpenCode / Agent Skills 标准）
mkdir -p .agents/skills
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git .agents/skills/standalone-doc-skill

# 或 Claude Code 全局用户级安装
mkdir -p ~/.claude/skills
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git ~/.claude/skills/standalone-doc-skill
```

**Windows（PowerShell）：**
```powershell
# 项目级安装（Antigravity / Codex / OpenCode / Agent Skills 标准）
New-Item -ItemType Directory -Force -Path ".agents\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git ".agents\skills\standalone-doc-skill"

# 或 Claude Code 全局用户级安装
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git "$HOME\.claude\skills\standalone-doc-skill"
```

> **只用 ChatGPT / Claude 网页版（不装命令行）？** 直接把 [SKILL.md](SKILL.md) 复制到 Project Instructions 或 Custom GPT 指令里即可（如需可选润色再附上 [references/humanize-plain-style.md](references/humanize-plain-style.md)）。在不支持隔离子 Agent 的网页环境里，技能会诚实降级输出“最小审查包”（标为`已自检，待独立审查`），方便你直接粘进全新空白窗口完成盲审。

### 2. 用自然语言直接触发（跨平台通用入口）

新开会话（或在刚生成交付稿的对话末尾）直接发送：

```text
请帮我审查并修订 examples/before-chat-polluted.md，参考材料是 examples/source-chat-excerpt.md，让没参与过我们聊天的人也能独立读懂并照着执行。
```

*（在支持显式提及技能的宿主如 Codex 中，也可加上 `$standalone-doc-skill` 前缀。）*

**接下来会发生什么（第 0 步硬停止门禁）：**
因为上面故意没有写目标读者、阅读任务、执行档位和是否润色，Agent 会**立刻硬停止**，在可见回复正文中用简洁的 4 项编号清单一次问齐——绝不擅自套默认值，也不提前改稿。

---

## 工作原理

```mermaid
flowchart TD
    A["接收草稿与可选参考资料"] --> B["第 0 步：前置确认门禁（核对 4 项输入）"]
    B -->|"缺任意一项"| B1["硬停止：在可见正文完整列出缺失项编号提问并等待"]
    B1 --> B
    B -->|"全部确认（或明示按默认执行）"| C["第 1–2 步：通读与去污染（聊天残留 / 前序延续词 / 孤儿符号）"]
    C --> D{"是否开启表达润色？"}
    D -->|"是"| E["按需读取 references/humanize-plain-style.md（四条保真红线）"]
    D -->|"否"| F["第 3 步：要素保真与符号一致性复核"]
    E --> F
    F --> G{"所选执行档位？"}
    G -->|"极速档"| H["输出正文 + 最小审查包（已自检，待独立审查）"]
    G -->|"标准档 / 深度档"| I["第 4 步：全新无历史独立盲审（超 2 万字符自动快照防截断）"]
    I --> J{"是否仍有阻断缺口？"}
    J -->|"无（或二轮通过后冻结）"| K["第 5 步：交付固定正文 + 5 项修改可核对清单"]
    J -->|"有来源支撑且未满 2 轮"| C
    J -->|"缺来源或已满 2 轮"| L["标为存在关键缺口的草稿并集中追问"]
```

### 三档执行策略速查

| 档位 | 适用场景 | 参考资料读取策略 | 独立盲审读者策略 | 最高可达状态 |
| --- | --- | --- | --- | --- |
| **`极速档（Fast）`** | 便签、内部同步、快速去污染 | 成稿轮为主 + 缺词定向检索 | 跳过自动调用，提供最小审查包 | `已自检，待独立审查` |
| **`标准档（Standard，推荐）`** | 绝大多数技术方案、报告、文档 | 成稿轮为基准 + 按需定向查早期轮 | 默认 1 轮（优先较快/轻量模型如 `flash`）；有阻断修复后最多第 2 轮 | `已完成独立审查` |
| **`深度档（Deep）`** | 重要论文笔记、对外发布、长篇理论 | 通读全部参考资料与完整演进轮次 | 同级高推理模型执行 1–2 轮深审 | `已完成独立审查` |

---

## 诚实的跨平台验证矩阵

我们明确区分**已完成端到端实测**与**符合 Agent Skills 规范兼容（欢迎社区实测反馈）**的环境（完整细节与纯净环境复现步骤见 [docs/verification-matrix.md](docs/verification-matrix.md)）：

- **已完成端到端实测**：**Antigravity**（软隔离 + 日志行为核验）、**Codex**（自动发现 + 第 0 步硬停止 + 全流程）、**ChatGPT / Claude 网页版**（第 0 步硬停止与无子代理降级回退）。
- **规范兼容（欢迎社区测试 PR）**：**Claude Code**、**Cursor**、**Gemini CLI**、**OpenCode** —— 纯 Markdown 遵循标准规范，零平台绑定。

关于完整架构原理、隔离核验机制以及 `v0.1.0 → v0.5.0` 的真实踩坑迭代记录，请查看 [docs/design-and-spec.md](docs/design-and-spec.md) 与 [CHANGELOG.md](CHANGELOG.md)。

---

## 仓库结构

```text
standalone-doc-skill/
├── SKILL.md                              # 核心技能入口（v0.5.0，英文主版含中英双语例词）
├── references/
│   └── humanize-plain-style.md           # 按需加载的“说人话 + 去 AI 味”润色手册
├── examples/
│   ├── before-chat-polluted.md           # 原创合成的受污染草稿输入
│   ├── source-chat-excerpt.md            # 原创合成的多轮参考对话摘录
│   └── after-standalone.md               # 修订后的独立交付成稿 + 5 项清单示例
├── docs/
│   ├── assets/
│   │   └── hero-before-after.png         # 原创 Before/After 首屏视觉对比图
│   ├── design-and-spec.md                # 完整设计原理、安全不变量与致谢
│   └── verification-matrix.md            # 诚实跨平台验证矩阵与纯净复现指南
├── CHANGELOG.md                          # v0.1.0 -> v0.5.0 实战演进史
├── README.md                             # 英文主文档
├── README.zh-CN.md                       # 中文完整同步文档
└── LICENSE                               # MIT 开源协议
```

---

## 许可协议与致谢

- 采用 [MIT License](LICENSE) 开源；本协议仅覆盖本仓库中的原创文件。
- 方法论灵感致谢 [Anthropic `doc-coauthoring`](https://github.com/anthropics/skills/blob/main/skills/doc-coauthoring/SKILL.md)、[`blader/humanizer`](https://github.com/blader/humanizer/blob/main/SKILL.md)、[`ELI5`](https://github.com/DreambigOu/ELI5/blob/main/skills/eli5/SKILL.md) 与 [`writing-skills`](https://github.com/benjaminjackson/writing-skills/blob/main/documentation/skills/write/SKILL.md#3-what-never-gets-written)。本技能全部规则均为独立原创编写并经多轮真实盲测打磨。
- 欢迎提交 Issue、跨宿主实测报告与边界样例 PR！
