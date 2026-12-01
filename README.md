# MultiAgent-workflow-config

这份个人配置让 T3 主会话按任务读取工程、文档或个人工作 Skill。源文件保存在本仓库，安装入口位于本机 T3 数据目录。业务项目可以直接使用已有的团队规范。

## 主 Agent 与额度切换

新会话默认由 AGY `gemini-4-neon`（high）与用户对话、分发任务和交付。用户在 T3 选择器里主动换模型，或在对话中明确要求换主 Agent 时，由新主 Agent 沿用同一条路由和当前任务进度。

已有备用设置会保留。首次安装的额度备用主 Agent 为 Codex `gpt-6.2-astra`（medium）。T3 为新会话选默认模型时，如果观测到适用额度窗口已用满，且备用模型可用，就会选用备用。项目的显式设置和用户当次选定的模型仍按 T3 的优先级生效。运行中的主会话若已因限额停止，可以在原线程选择备用模型后继续。交接时核对已有产物与子会话，避免重复派工。

工程编码固定使用独立的 Codex `gpt-6.2-astra`（ultra）子会话。主控切换不改变编码和审查的分工。

Cursor 的 Claude Opus 5.5（medium）有单独的额度切换规则，适用于主控、方案复核和技术裁决等角色。Cursor 明确报告额度用尽时，工作流会查询 AGY 的模型目录。如果 AGY 提供 Claude Opus 5.5（medium），就用它继续未完成的工作。如果目录中缺少该模型或档位，主控会说明当前无法接续。

## 任务分工

| 工作 | 执行安排 |
| --- | --- |
| 工程 | Codex Astra ultra 设计 → Cursor Claude Opus 5.5 medium 复核 → 用户确认 → Codex Astra ultra 编码 → Codex Astra ultra 与 AGY Neon high 各自独立审查。存在实质分歧时，由同一款 Opus 模型裁决。 |
| 执行已批准的开发计划 | 主控核对原计划和工作区后直接创建 `[Coding/Codex]` 子会话。 |
| 日常文档 | 当前主控定调，Codex Sol ultra 调研、起草，DeepSeek Pro 润色，主控交付。 |
| 个人工作 | 简单请求直接处理。较重的任务交给 Codex Sol ultra，长文总结按需交给 DeepSeek Pro。 |

每次通过 T3 委派时，子线程按 `[阶段/Provider]` 命名。主控在交付中附上实际运行模型和子线程链接。用户当次的明确要求优先。具体分工见 [路由规则](rules/t3-workflow-router.md)、[工程 Skill](skills/t3-eng-workflow/SKILL.md)、[文档 Skill](skills/t3-doc-workflow/SKILL.md) 和[个人工作 Skill](skills/t3-personal-workflow/SKILL.md)。

## 本机安装

在已初始化 T3、已配置相应 Provider 的 macOS 环境运行。脚本使用 Python 3 标准库。

```sh
git clone https://github.com/AU-Pro/MultiAgent-workflow-config.git ~/.agents/MultiAgent-workflow-config
cd ~/.agents/MultiAgent-workflow-config
./install.sh
./install.sh --check
```

默认数据目录是 `~/.t3/userdata`。自定义 T3 数据目录时传 `--base-dir /path/to/t3-base` 或设置 `T3CODE_HOME`。安装器合并当前 T3 配置，设置默认与额度备用主 Agent，并将三份 Skill 和路由链接到 `userdata/personal-workflow/`。同一命令可以重复运行。`--check` 只核对本机安装与仓库配置是否一致。

| T3 Provider | 如何加载共同入口 |
| --- | --- |
| Antigravity | 在 T3 为该实例实际使用的私有目录内挂载 `config/GEMINI.md`，并把三个 Skill 分别链接进同一实例的 `antigravity-acp/skills/`。 |
| Codex | 通过 T3 启动参数 `-c developer_instructions=…` 给出私有入口。Codex 继续读取自己的 AGENTS.md、登录和历史记录。在 T3 会话中，启动参数优先于 config.toml 中的同名标量，已有额外偏好宜放在 AGENTS.md。 |
| Cursor | 本机 Cursor SDK 的 `sessionStart` 钩子在 T3 的 Cursor worker 下读取入口。独立 Cursor 收到空结果。安装器在已有钩子列表中追加本项。 |
| DeepSeek Harness | 只给 T3 的本地 `dsh` 实例追加 ACP 配置补丁。它加载共同入口并单独注册这三个 Skill，同时保留 Harness 原有指令和 Skill 来源。 |
| Claude Agent | 若已有此 T3 实例，使用其原生 `--append-system-prompt-file` 加载共同入口。启用状态由用户控制。 |

安装会迁移旧版安装器在普通 AGY 配置目录留下的本仓库链接和清单项。日常修改路由、Skill 正文后同步仓库即可。添加 Provider 实例或更新安装器后，重新运行安装和自检。已启动的 Provider 会话可能需要在下次初始化时读取新入口。T3 的 Skill 菜单由各 Provider 管理，工作流也能直接按绝对路径读取。

其他 Provider 若有自己的指令接口，可指向相同的 `userdata/personal-workflow/entry.md`。安装器会列出已启用但尚无加载适配的实例。
