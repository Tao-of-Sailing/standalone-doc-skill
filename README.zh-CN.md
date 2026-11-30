<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-standalone-doc-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-standalone-doc-light.png" />
    <img alt="standalone-doc-skill · 航道 Tao.S" src="https://raw.githubusercontent.com/Tao-of-Sailing/Tao-of-Sailing/main/assets/banners/banner-standalone-doc-light.png" width="100%" />
  </picture>
</p>

# standalone-doc-skill

**让没看过聊天记录的人，也能读懂并使用你的 AI 文档。**

告别“上下文污染”——从原始资料补齐背景、解释前序术语与孤儿符号，按需开启理解重塑或去防御/去 AI 味润色，再让没看过聊天记录的独立读者检查文档。

[![航道 Tao.S](https://img.shields.io/badge/%E8%88%AA%E9%81%93-Tao.S-C88A3B?style=flat-square&labelColor=1D2F38)](https://github.com/Tao-of-Sailing)
[![License: MIT](https://img.shields.io/badge/License-MIT-586B72?style=flat-square&labelColor=1D2F38)](LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/Agent_Skills-SKILL.md-5C95A8?style=flat-square&labelColor=1D2F38)](https://agentskills.io/)
[![Version](https://img.shields.io/badge/version-0.6.0-586B72?style=flat-square&labelColor=1D2F38)](CHANGELOG.md)
[![Dependencies](https://img.shields.io/badge/runtime_dependencies-none-5C95A8?style=flat-square&labelColor=1D2F38)](#它是什么以及你需要提供什么)

[English](README.md) | **简体中文**

---

![修订前后对比图：展示 standalone-doc-skill 如何让没看过聊天记录的新读者也能读懂并使用文档](docs/assets/hero-before-after.zh-CN.png)

*上图为 100% 原创合成的预期格式示意（非实时运行日志）。完整可试跑英文输入、预期格式与操作类阻塞测试用例见 [examples/before-chat-polluted.md](examples/before-chat-polluted.md)、[examples/source-chat-excerpt.md](examples/source-chat-excerpt.md)、[examples/after-standalone.md](examples/after-standalone.md) 与 [examples/blocking-migration-test.md](examples/blocking-migration-test.md)。*

---

## 核心痛点：上下文污染（Context Pollution）

和 AI 聊了 20 轮共同打磨出一份方案、报告或论文草稿。**你自己读起来行云流水**——因为你的大脑自动补齐了过去一小时里讨论过的所有背景。

**但发给没参与聊天的同事、导师或客户，文档里往往埋满了隐形暗坑：**

- **不明聊天代号**：*“相比前面讨论的路线 R，方案 B 延迟更低……”*
- **前序材料延续词**：承接上一份文档带入的术语（如 `Quiet Window`），新读者手里根本没有前序材料。
- **未随附私有引用与孤儿符号**：指向缺失文件的引用（如 `draft_notes_v2.md`），或顺带定义一次、后文从未再使用的孤儿变量（如 `β₀`）。
- **聊天残留与 AI 套话**：*“你说得对，已按刚才讨论修改！”*、*“标志着构建稳健、无缝范式的里程碑一步”*、*“如需做成 PPT 随时告诉我！”*。

普通的一句*“帮我润色一下”*只能修语病，**修不了上下文盲区**。刚陪你聊完的 AI 和你共享同一份记忆，看不出陌生人哪里会卡壳，缺资料时还可能编造听起来很合理的解释。

---

## 它和“普通润色”或文风去 AI 味工具有何不同？

| 关注维度 | 普通提示词“帮我润色” | 偏重文风去 AI 味的技能（如 [`blader/humanizer`](https://github.com/blader/humanizer)） | `standalone-doc-skill` |
| --- | --- | --- | --- |
| 主要覆盖范围 | 表层语法、流畅度与措辞 | 识别并清理 AI 写作痕迹与套话 | 让多轮对话草稿脱离聊天记录后仍可读、可用 |
| 聊天代号与前序材料延续词 | 依赖临时追问 | 不在核心文风定位内 | 严格按用户提供的来源补全；核心缺失必须暂停提问 |
| 孤儿符号与未随附私有引用 | 很少系统排查 | 不在核心文风定位内 | 主 Agent + 独立读者双向排查 + 正文外清单显式提醒 |
| 晦涩顺序与抽象公式/机制 | 可能误改公式或乱加类比 | 保持原文叙述顺序 | 可选 **`重塑（Reshape）`** 按理解依赖重排，配经算术核验的标注小算例与静态表格 |
| 防御性自贬与叠词保留 | 常顺手加客套免责声明 | 清理常规 AI 套话 | 可选 **`润色（Polish）`** 合并叠词与去防御性写作，按体裁严守`零丢边界`红线 |
| 操作步骤、公式与适用边界 | 容易把限制条件当废话删掉 | 聚焦表达而非任务阻塞校验 | 四条保真红线 + 操作类任务缺步骤强制阻塞（严禁缩小任务） |
| 动工前对齐读者、用途与档位 | 常直接开始改稿 | 通常收到文本即直接改写 | 第 0 步硬停止门禁：缺项时直接在可见正文列出 4 项正交选择并等待 |
| 无历史上下文独立盲审 | 同会话自检（共享盲区） | 单轮文本润色 | 派全新无历史读者做理解迁徙检查（或输出含自检题的手工盲审包） |

*（以上对比基于 `blader/humanizer` 与 `standalone-doc-skill` `v0.6.0` 的公开定位；二者定位互补，本技能可选润色手册中的按簇去 AI 味与去防御思路亦受 [`blader/humanizer`](https://github.com/blader/humanizer) 与 [`Kiterlin/anti-defensive-writing`](https://github.com/Kiterlin/anti-defensive-writing) 启发。）*

---

## 它是什么，以及你需要提供什么

`standalone-doc-skill` 是一个**纯 Markdown 编写的 Agent Skill**（[SKILL.md](SKILL.md) + 两份按需加载手册：[references/humanize-plain-style.md](references/humanize-plain-style.md) 与 [references/comprehension-and-examples.md](references/comprehension-and-examples.md)），**不打包任何二进制可执行文件、不依赖付费外部 API、不依赖 MCP 服务器或特定宿主插件**。

| 你提供 | `standalone-doc-skill` 交付 |
| --- | --- |
| 已有草稿（Markdown、纯文本、聊天草稿，或不可原地编辑的 PDF/PPT） | 无损另存的独立修订稿（`<原名>.reviewed.<扩展名>`；PDF/PPT 默认 `<原名>.reviewed.md`；聊天草稿输出整段可复制正文块） |
| 可选有效来源（对话记录、前序文档、笔记） | 严守“禁止编造”规则的上下文补全、前序术语解释、符号桥接与（仅重塑模式下允许的）显眼标注教学小算例 |
| 4 项前置输入（目标读者、阅读任务、执行档位、Q4 润色与重塑 4 档开关） | 正文之外诚实标明三选一 **交付状态**（`已完成独立审查` / `已自检，待独立审查` / `存在关键缺口的草稿`）+ **5 项修改可核对清单**（拆清 `Fidelity` / `Comprehension` / `Visual` 核验结果） |

**诚实边界说明：**
- **技能本身零运行依赖**：运行费用取决于你所用的 AI 客户端与模型额度。（若选用 `npx skills` CLI 安装，该安装工具本身需要 Node.js `>= 22.20.0`。）
- **不接管从零创作与视觉排版**：只审查修订已有草稿；无源文件的 PDF/PPT 输出 Markdown 并在正文外提示原图表与版式需人工回填。
- **关于“已完成独立审查”的边界**：它代表在已核验隔离条件下完成了约定范围的可理解性与内部/来源一致性检查，**不等于**事实、学术或生产正确性的绝对保证，也不能保证模型永不出错。
- **自动跟随用户语言**：核心 [SKILL.md](SKILL.md) 用简洁英文编写并内置中英双语高频残留与去 AI 味例词，强制要求所有提问、修订正文与交付清单严格使用与用户及原稿一致的语言。

---

## 60 秒快速上手（安装与首次试跑）

本仓库在各宿主中**使用同一套技能规则**；具体安装位置、自动发现方式、文件读取、隔离能力与最高可达审查状态取决于宿主（详见 [docs/verification-matrix.md](docs/verification-matrix.md)）。

### 1. 选择一种方式安装

#### 方式 A：Skills CLI（`npx skills`，项目级安装，推荐）
安装工具需要 Node.js `>= 22.20.0`（已在 `skills` v1.9.1 实测通过；会把 `SKILL.md`、`references/` 与 `examples/` 完整复制到 `./.agents/skills/standalone-doc-skill/`）：

```bash
# 安装到当前项目
npx skills add Tao-of-Sailing/standalone-doc-skill --skill standalone-doc-skill

# 后续更新
npx skills update standalone-doc-skill -p

# 卸载（仅删除本技能目录）
npx skills remove standalone-doc-skill
```

#### 方式 B：Git Clone（无需 Node.js）

**macOS / Linux（Bash / Zsh）：**
```bash
# 项目级安装（Antigravity / Codex / OpenCode / Agent Skills 标准）
mkdir -p .agents/skills
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git .agents/skills/standalone-doc-skill
# 更新：git -C .agents/skills/standalone-doc-skill pull --ff-only
# 卸载：rm -rf .agents/skills/standalone-doc-skill

# 或 Claude Code 用户级安装
mkdir -p ~/.claude/skills
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git ~/.claude/skills/standalone-doc-skill
# 更新：git -C ~/.claude/skills/standalone-doc-skill pull --ff-only
# 卸载：rm -rf ~/.claude/skills/standalone-doc-skill
```

**Windows（PowerShell）：**
```powershell
# 项目级安装
New-Item -ItemType Directory -Force -Path ".agents\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git ".agents\skills\standalone-doc-skill"
# 更新：git -C ".agents\skills\standalone-doc-skill" pull --ff-only
# 卸载：Remove-Item -Recurse -Force ".agents\skills\standalone-doc-skill"

# 或 Claude Code 用户级安装
New-Item -ItemType Directory -Force -Path "$HOME\.claude\skills" | Out-Null
git clone https://github.com/Tao-of-Sailing/standalone-doc-skill.git "$HOME\.claude\skills\standalone-doc-skill"
# 更新：git -C "$HOME\.claude\skills\standalone-doc-skill" pull --ff-only
# 卸载：Remove-Item -Recurse -Force "$HOME\.claude\skills\standalone-doc-skill"
```

#### 方式 C：GitHub Release `.skill` 交付包
可在 [Release v0.6.0](https://github.com/Tao-of-Sailing/standalone-doc-skill/releases/tag/v0.6.0) 下载 `standalone-doc-skill-v0.6.0.skill`（经校验的 ZIP 压缩包，内含 `SKILL.md` 与 `references/` 下两份按需指南）。
- *说明*：是否支持一键导入 `.skill` 取决于宿主（直接解压到 `.agents/skills/` 或 `~/.claude/skills/` 均可通用）。注意 `.skill` 只包含运行文件、**不含 `examples/`**；若想跑下方样例，请单独下载 [before-chat-polluted.md](examples/before-chat-polluted.md) 与 [source-chat-excerpt.md](examples/source-chat-excerpt.md)。

#### 方式 D：网页版对话（ChatGPT / Claude 网页端，无需命令行）
- **重要长度限制**：`SKILL.md` 实测 `22,700` 字符，超过 ChatGPT Projects 与 Custom GPTs 指令框的 **8,000 字符上限**，**不要全文粘贴进指令框**。
- **推荐网页用法**：将 [SKILL.md](SKILL.md)（需要润色时附 [references/humanize-plain-style.md](references/humanize-plain-style.md)，需要理解重塑时附 [references/comprehension-and-examples.md](references/comprehension-and-examples.md)）作为 **Project / Knowledge 文件上传**（或在普通对话中直接作为附件发送），并在指令栏写一句短指引：*“请严格遵循附件 `SKILL.md` 中的全部规则（含第 0 步前置确认门禁）。”*
- 网页端不支持拉起无历史隔离的子 Agent，技能会诚实降级为输出含 **3–4 道无答案自检题** 的**手工盲审包**（标为 `已自检，待独立审查`），方便你粘贴到全新空白对话窗口完成盲审。

---

### 2. 立即首次试跑（工作目录：你的项目根目录）

按**项目级安装**（方式 A 或 B）完成后，在**项目根目录**（存在 `.agents/skills/standalone-doc-skill/` 的目录）新开会话，直接发送下方参数完整的指令即可一步看到完整效果：

```text
使用 standalone-doc-skill。
草稿：.agents/skills/standalone-doc-skill/examples/before-chat-polluted.md
来源：.agents/skills/standalone-doc-skill/examples/source-chat-excerpt.md
读者：熟悉 HTTP 和限流的后端工程师，未看过聊天记录。
任务：理解架构选择和限流规则，并核对部署后 HTTP 429 响应要求。
档位：Standard。
润色与重塑模式：1) Off。
保留原稿，另存修订稿。
如果无法确认独立读者的隔离条件，输出手工盲审包并标为已自检。
```

- **如果你按 Claude Code 用户级安装**：把路径替换为 `~/.claude/skills/standalone-doc-skill/examples/...`（Windows 为 `$HOME\.claude\skills\standalone-doc-skill\examples\...`）。
- **如果你直接在本技能仓库根目录内运行**：直接使用 `examples/before-chat-polluted.md` 与 `examples/source-chat-excerpt.md`。
- **平时嫌写全 4 项麻烦？** 直接丢草稿就行——只要缺任意一项，**第 0 步硬停止门禁**会自动停下来，在可见正文中一次问齐（缺参门禁测试与操作类任务阻塞测试见 [docs/verification-matrix.md](docs/verification-matrix.md) 与 [examples/blocking-migration-test.md](examples/blocking-migration-test.md)）。

---

## 工作原理

```mermaid
flowchart TD
    A["接收草稿与可选参考资料"] --> B["第 0 步：前置确认门禁（核对 4 项输入）"]
    B -->|"缺任意一项"| B1["硬停止：在可见正文完整列出缺失项编号提问并等待"]
    B1 --> B
    B -->|"全部确认（或明示按默认执行）"| C["第 1–2 步：通读与去污染（聊天残留 / 前序延续词 / 孤儿符号）"]
    C --> D{"Q4 润色与重塑模式？"}
    D -->|"1) 关闭"| F["第 3 步：局部修订与要素/符号一致性复核"]
    D -->|"2) 仅表达润色"| E2["按需读 humanize-plain-style.md（去防御 + 去AI，锁结构）"]
    D -->|"3) 仅理解重塑"| E3["按需读 comprehension-and-examples.md（依赖重排 + 标注算例）"]
    D -->|"4) 重塑 + 润色全开"| E4["依次读取两份手册（先重塑依赖，再润色表达）"]
    E2 --> F
    E3 --> F
    E4 --> F
    F --> G{"所选执行档位？"}
    G -->|"极速档"| H["输出正文 + 最小审查包（含 3–4 道无答案自检题）"]
    G -->|"标准档 / 深度档"| I["第 4 步：全新无历史独立盲审（含迁徙理解题；超 2 万字符快照防截断）"]
    I --> J{"是否仍有阻断缺口？"}
    J -->|"无（或二轮通过后冻结）"| K["第 5 步：交付固定正文 + 5 项清单（拆清三维核验）"]
    J -->|"有来源支撑且未满 2 轮"| C
    J -->|"缺来源或已满 2 轮"| L["标为存在关键缺口的草稿并集中追问"]
```

### 三档执行策略速查

| 档位 | 适用场景 | 参考资料读取策略 | 独立盲审读者策略 | 最高可达状态 |
| --- | --- | --- | --- | --- |
| **`极速档（Fast）`** | 便签、内部同步、快速去污染 | 成稿轮为主 + 缺词定向检索 | 跳过自动调用，提供含 3–4 道自检题的最小审查包 | `已自检，待独立审查` |
| **`标准档（Standard，推荐）`** | 绝大多数技术方案、报告、文档 | 成稿轮为基准 + 按需定向查早期轮 | 默认 1 轮（宿主支持时优先较快/轻量模型）；有阻断修复后最多第 2 轮 | `已完成独立审查` |
| **`深度档（Deep）`** | 重要论文笔记、对外发布、长篇理论 | 通读全部参考资料与完整演进轮次 | 同级高推理模型执行 1–2 轮深审 | `已完成独立审查` |

---

## 兼容性与验证边界摘要

延续 **航道 Tao.S** 的诚实披露原则，我们将 **维护者自测**、**有公开记录可复核** 与 **仅规范兼容（待验证）** 严格区分——完整逐宿主明细（安装路径、测试日期、模型版本、隔离能力、降级方式与 T01–T15 验收用例）见 [docs/verification-matrix.md](docs/verification-matrix.md)：

- **`v0.6.0` 已验证（Antigravity，2026-11-30）**：在 5 组独立子代理中完成 10 个实测场景（`T02, T03, T05, T06, T07, T08, T12, T13, T14, T15`）——覆盖 `1) Off` 零误读参考文件、防防御写作与 SOP 阻塞防降级、`3) Reshape Only` 保原严谨语体重排+算例、`4) 全开` 搭配 `0` 次越界读取的盲审反事实检验，以及 `validate-skill-bundle.py --pack` 全通过。*（说明：`T04, T09, T10` 尚未在 `v0.6.0` 上重跑。）*
- **`v0.5.0` 既有验证记录（2026-11-27 / 2026-11-28）**：**Codex**（自动发现 + 第 0 步硬停止 + 全流程）、<strong>Skills CLI（<code>npx skills</code> v1.9.1）</strong>（空白临时项目 `list / add / update / remove`）、**ChatGPT 网页端**（第 0 步与 8,000 字符上限）——以上宿主待随 `v0.6.0` 复测。
- **遵循规范兼容（维护者尚未直接实测）**：**Claude Code**、**Cursor**、**Gemini CLI**、**OpenCode** —— 欢迎社区提交实测反馈。

关于完整设计原理、隔离不变量与 `v0.1.0 → v0.6.0` 的演进记录，见 [docs/design-and-spec.md](docs/design-and-spec.md) 与 [CHANGELOG.md](CHANGELOG.md)。

---

## 仓库结构

```text
standalone-doc-skill/
├── SKILL.md                              # 核心技能入口（v0.6.0，英文主版含中英双语例词）
├── references/
│   ├── humanize-plain-style.md           # 按需加载：说人话 + 去 AI 味 + 按体裁去防御写作指南
│   └── comprehension-and-examples.md     # 按需加载：依赖重排、四分层、标注小算例与静态表格兜底
├── examples/
│   ├── before-chat-polluted.md           # 原创合成的受污染草稿输入
│   ├── source-chat-excerpt.md            # 原创合成的 2 轮参考对话摘录
│   ├── after-standalone.md               # 预期独立交付正文 + 5 项清单格式示意
│   └── blocking-migration-test.md        # 操作类任务缺步骤强制阻塞对照用例
├── docs/
│   ├── assets/
│   │   ├── hero-before-after.png         # 原创英文版 Before/After 首屏对比图
│   │   └── hero-before-after.zh-CN.png   # 原创中文版 Before/After 首屏对比图
│   ├── design-and-spec.md                # 完整设计原理、安全不变量与致谢
│   └── verification-matrix.md            # 逐宿主验证矩阵、证据边界与 T01–T15 验收表
├── CHANGELOG.md                          # v0.1.0 -> v0.6.0 实战演进史
├── README.md                             # 英文主文档
├── README.zh-CN.md                       # 中文完整同步文档
└── LICENSE                               # MIT 开源协议
```

---

## 许可协议与致谢

- 采用 [MIT License](LICENSE) 开源；本协议仅覆盖本仓库中的原创文件。
- 方法论灵感致谢 [Anthropic `doc-coauthoring`](https://github.com/anthropics/skills/blob/main/skills/doc-coauthoring/SKILL.md)（独立读者验证）、[`blader/humanizer`](https://github.com/blader/humanizer/blob/main/SKILL.md)（按簇去 AI 味扫描）、[`Kiterlin/anti-defensive-writing`](https://github.com/Kiterlin/anti-defensive-writing)（正面定界与叠词清理）、[`ELI5`](https://github.com/DreambigOu/ELI5/blob/main/skills/eli5/SKILL.md)（读者画像适配）与 [`writing-skills`](https://github.com/benjaminjackson/writing-skills/blob/main/documentation/skills/write/SKILL.md#3-what-never-gets-written)（会话残留清理）。本技能全部规则均为独立原创编写并经多轮真实盲测打磨。
- 欢迎提交 Issue、跨宿主实测报告与边界用例 PR！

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
