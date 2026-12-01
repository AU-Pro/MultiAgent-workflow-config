# MultiAgent-workflow-config

个人全局多 Agent 编排配置仓库，专为 **T3 Code**（及类似 Multi-Agent 控制面）设计，与任何具体业务项目仓库完全解耦，不会向业务 Git 仓库引入任何配置文件。

## 设计原则

1. **零业务仓库污染**：所有规则与 Skill 仅存放在本机全局目录 `~/.agents/MultiAgent-workflow-config/`，不写入任何开发项目目录。
2. **严格 T3 Code 专属（防止独立开发误触发）**：
   - 本仓库**仅挂载给 T3 Code 主控使用的 Antigravity 全局配置**，不挂载给 `~/.codex/`、`~/.cursor/` 或 `~/.claude/`。
   - 所有 Skill 的 `description`、正文前置检查及全局路由规则均包含强制环境门禁：**仅当会话运行在 T3 Code 顶层主控线程（工具集中存在 `t3-code` MCP 的 `delegate_task` / `orchestrator_capabilities`）时生效**；独立运行的 Antigravity / Codex / Cursor 或被委派的子 Agent 必须忽略。
3. **固定默认流 + 对话级临时覆盖（Defaults + Runtime Override）**：
   - 日常开发、文档、个人事务按固定工作流自动执行；
   - 若某次任务需要临时换模型、跳过阶段、增减审查等，直接在与 T3 的对话中口头说明即可覆盖当次会话，无需修改配置文件。
4. **会话与工作留痕（Session Traceability）**：
   - 每次 `delegate_task` 强制使用规范 `title`（如 `[Plan/Codex] ...`、`[Review/AGY] ...`、`[Polish/DeepSeek] ...`）与统一任务抬头，方便在 T3 子线程及底层 Provider 历史会话中检索；
   - 主控最终汇报自动附带各阶段子 Agent 线程链接，一键回看完整执行过程，且不向业务仓库写入临时留痕文件。

## 目录结构

```text
MultiAgent-workflow-config/
├── README.md
├── install.sh                         # 本机挂载脚本（仅配置 Antigravity 全局挂载）
├── rules/
│   └── t3-workflow-router.md          # T3 Code 顶层主控全局路由总纲
└── skills/
    ├── t3-eng-workflow/
    │   └── SKILL.md                   # 开发工程工作流
    ├── t3-doc-workflow/
    │   └── SKILL.md                   # 日常文档工作流
    └── t3-personal-workflow/
        └── SKILL.md                   # 个人工作事务工作流
```

## 默认角色与模型矩阵

### 1. 开发工程工作流（`t3-eng-workflow`）

| 阶段 / 角色 | Provider | Model | 推理参数 | 职责 |
| :--- | :--- | :--- | :--- | :--- |
| **主控 / 需求下达 / 最终沟通** | `antigravity` | `gemini-4-neon` | `thought_level: "high"` | 顶层会话主控：澄清需求、派发任务、汇总裁决、唯一对外沟通 |
| **Plan 设计者** | `codex` | `gpt-6.2-astra` | `reasoningEffort: "ultra"` | 架构设计、详细技术方案与实施拆解（`interactionMode: "plan"`） |
| **Plan 复核者** | `cursor` | `claude-opus-5-5` | `effort: "high"` | 复核技术方案的完整性、风险与边界条件 |
| **Coding 执行者** | `codex` | `gpt-6.2-astra` | `reasoningEffort: "ultra"` | 按批准方案执行代码实现与测试验证 |
| **Review 审查组（双路并行）** | `codex` + `antigravity` | `gpt-6.2-astra` + `gemini-4-neon` | `ultra` + `high` | 各自新启独立子 Agent 并行审查代码改动 |
| **关键决策 / 裁决者** | `cursor` | `claude-opus-5-5` | `effort: "high"` | 出现路线分歧或 Review 冲突时参与决策 |

### 2. 日常文档 & 个人工作事务（`t3-doc-workflow` / `t3-personal-workflow`）

| 阶段 / 角色 | Provider | Model | 推理参数 | 职责 |
| :--- | :--- | :--- | :--- | :--- |
| **主控 / 统筹与沟通** | `antigravity` | `gemini-4-neon` | `thought_level: "high"` | 对齐目标、确认提纲、调度子 Agent、最终交付 |
| **深度执行任务** | `codex` | `gpt-6.2-sol` | `reasoningEffort: "ultra"` | 资料调研、结构化起草、数据分析、个人脚本与核心执行 |
| **文字总结与表达优化** | `acpRegistry_deepseek_harness` | `["deepseek-official","deepseek-v4-pro"]` *(DeepSeek-V4-Pro / 兼容后续 4.1-pro)* | `reasoning_effort: "high"` | 总结提炼、文字润色、逻辑顺滑度与可读性优化 |

> 注：委派 DeepSeek Harness 前，主控会先调用 `orchestrator_capabilities(search="deepseek")` 核验最新模型 ID（若 DeepSeek 目录新增 `4.1-pro` 模型 ID，优先选用）。

## 本机安装与更新

```bash
git clone https://github.com/AU-Pro/MultiAgent-workflow-config.git ~/.agents/MultiAgent-workflow-config
bash ~/.agents/MultiAgent-workflow-config/install.sh
```

后续更新只需在 `~/.agents/MultiAgent-workflow-config` 中 `git pull`，因为全局路由规则和 `skills.json` 均直接引用此仓库，拉取即生效。
