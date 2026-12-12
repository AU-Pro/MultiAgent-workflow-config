# MultiAgent-workflow-config

这份个人配置让 T3 主会话按任务读取工程、文档或个人工作 Skill。源文件保存在本仓库，安装入口位于本机 T3 数据目录。业务项目可以直接使用已有的团队规范。

## 在 T3 里切换开发工作流

默认使用**常规混合**，各角色按分工选择模型。要让主控和全部工程角色统一用 Codex `gpt-6.3-astra`（`reasoningEffort=ultra`），可以用自己的话说。

| 你可以这样说 | 效果 |
| --- | --- |
| 这个线程的开发工作流切到 6.3 Astra 模式。 | 只切换模式，后续工程任务沿用。 |
| 开发全流程都用 6.3 Astra，继续执行刚才批准的计划。 | 切换后接着做，保留已有进度。 |
| 仅这次修复用 6.3 Astra 模式，修好导出按钮。 | 只覆盖这项任务，做完、取消或终止后恢复之前的模式和主控。 |
| 切回常规混合，继续上次的开发任务。 | 恢复开启前的主控选择和常规角色分工。 |

模式只作用于当前线程的工程工作。讨论、引用、否定、要求开发这个功能或只为某个角色指定模型都不会切换。手动选了同款主控也不会自动开启。文档、个人任务和独立生图仍按各自 Skill 执行。

主控已经匹配时可以直接开始。需要换主控时，T3 的新设置从下一轮生效，在同一线程回复“继续”即可。主控核实实际 Provider、模型和档位后再执行，恢复时也会核实。等待审批、重试或中断不会提前结束单次模式。Astra 模式下额度耗尽或目标不可用会提示你，禁止自动换模型或降档。

## 工程分工

两种模式共用[工程流程](skills/t3-eng-workflow/SKILL.md)。主控明确范围，安排方案设计和评审，确认后分工编码，交接接口和测试结果，再由两个独立子会话并行审查同一版本。已批准的计划核对工作区后直接进入编码。即使模型相同，生图、修复、审查、验收和裁决仍各用独立会话。

- **常规混合**由实际主控协调。AGY Neon 负责产品和范围，Codex 6.2 Astra ultra 负责方案、核心编码、生图、安全评审与正确性验收，Cursor Grok high 负责技术审视、前端小修、局部修复和规范审查。范围明确且无架构影响的小改动由 Grok xhigh 评架构，其余架构评审和裁决用 Cursor Opus 5.5 medium，额度耗尽后按[路由规则](rules/t3-workflow-router.md)接续。Cursor 在任何角色改过交付代码都要验收最终版本。
- **6.3 Astra**统一主控及全部 13 个子角色的模型和档位。前端与小修、局部修复或主控角色改过交付代码时，要验收最终版本。
- **两种模式**都须解决双审的阻塞项，结构性返工也要验收。需要验收时由独立的 `[Review/Codex]` 给出 `Acceptance: Pass @ <version>`。交付附实际模型、档位和子会话链接。

[文档 Skill](skills/t3-doc-workflow/SKILL.md)和[个人 Skill](skills/t3-personal-workflow/SKILL.md)分别规定调研、起草、润色和图片任务的分工。

## 本机安装

在已初始化 T3、已配置相应 Provider 的 macOS 环境运行。脚本使用 Python 3 标准库。

```sh
git clone https://github.com/AU-Pro/MultiAgent-workflow-config.git ~/.agents/MultiAgent-workflow-config
cd ~/.agents/MultiAgent-workflow-config
./install.sh
./install.sh --check
```

默认数据目录是 `~/.t3/userdata`。自定义 T3 数据目录时传 `--base-dir /path/to/t3-base` 或设置 `T3CODE_HOME`。安装器分别保留已有的全局默认和额度备用主控。只补缺失的项，默认主控为 AGY `gemini-4-neon`（high），备用为 Codex `gpt-6.2-astra`（medium）。安装器将三份 Skill 和路由链接到 `userdata/personal-workflow/`。同一命令可以重复运行。`--check` 只核对本机安装与仓库配置是否一致。

| T3 Provider | 如何加载共同入口 |
| --- | --- |
| Antigravity | 在 T3 为该实例实际使用的私有目录内挂载 `config/GEMINI.md`，并把三个 Skill 分别链接进同一实例的 `antigravity-acp/skills/`。 |
| Codex | 通过 T3 启动参数 `-c developer_instructions=…` 给出私有入口。Codex 继续读取自己的 AGENTS.md、登录和历史记录。在 T3 会话中，启动参数优先于 config.toml 中的同名标量，已有额外偏好宜放在 AGENTS.md。 |
| Cursor | 本机 Cursor SDK 的 `sessionStart` 钩子在 T3 的 Cursor worker 下读取入口。独立 Cursor 收到空结果。安装器在已有钩子列表中追加本项。 |
| DeepSeek Harness | 只给 T3 的本地 `dsh` 实例追加 ACP 配置补丁。它加载共同入口并单独注册这三个 Skill，同时保留 Harness 原有指令和 Skill 来源。 |
| Claude Agent | 若已有此 T3 实例，使用其原生 `--append-system-prompt-file` 加载共同入口。启用状态由用户控制。 |

安装会迁移旧版安装器在普通 AGY 配置目录留下的本仓库链接和清单项。日常修改路由、Skill 正文后同步仓库即可。添加 Provider 实例或更新安装器后，重新运行安装和自检。已启动的 Provider 会话可能需要在下次初始化时读取新入口。T3 的 Skill 菜单由各 Provider 管理，工作流也能直接按绝对路径读取。

其他 Provider 若有自己的指令接口，可指向相同的 `userdata/personal-workflow/entry.md`。安装器会列出已启用但尚无加载适配的实例。
