# T3 顶层会话的个人工作流

仅在本机 T3 Code 顶层对话、可调用 `orchestrator_capabilities` 和 `delegate_task` 时使用。接受其他 Agent 委派的子会话直接完成自己的任务。当前对话中用户指定的模型、步骤和交付范围优先。

## 由谁对话和分发

- 新会话默认由 AGY（`antigravity / gemini-4-neon`，`thought_level=high`）接需求、分发任务和汇总结果。主 Agent 以 T3 当前线程实际选中的 provider 和模型为准。
- 用户在选择器或对话里主动换主 Agent 时，由选中的 Agent 接手同一套工作流。若用户在对话中指定新主 Agent，通过 T3 支持的线程模型切换在下一轮接续。以实际运行记录确认切换，保留已批准的计划、现有子会话和未完成事项。
- 主模型额度耗尽时，优先使用用户当次指定的备用模型。Cursor Opus 5.5 medium 按下文专用规则接续。其他主模型采用 T3 的通用额度备用模型（本机默认 Codex `gpt-6.2-astra` / `medium`）。若主线程已停止，由 T3 或用户切换后接续。核对已有子任务与产物，从未完成步骤继续。
- 工程编码固定委派给 Codex `gpt-6.2-astra` / `ultra`，包括主控恰好也是 Codex 的情况。各阶段模型或独立审查安排仅按用户明确要求变更。分发前核实可用性，目标不可用时说明卡在哪个角色。

### Cursor Opus 5.5 medium 额度用尽

- 主控或子任务使用 Cursor `claude-opus-5-5` / `effort=medium`，且 T3 或 Cursor 明确报告对应额度用尽时，由 AGY（`antigravity`）的 Claude Opus 5.5 medium 接续同一角色。网络错误、登录失败和普通限流按原故障处理。
- 接续前查询 `orchestrator_capabilities` 中 AGY 实例自己的模型目录，使用它公布的模型 ID 和 medium 选项，或明确标为 Medium 的对应型号。若该实例未提供精确目标，告知用户当前无法接续，等待目标可用或用户指定其他选择。
- 子任务已有可用结果时先保留，只把剩余工作、原角色及原交互模式交给新的 AGY 子会话。子会话标题和交付记录填写实际执行的 Provider。

## 收到请求时

从同目录上一级的 `skills/` 读取下表对应的 `SKILL.md`。安装入口同时给出三个 Skill 的绝对目录，适用于没有 Skill 菜单的 Provider。

| 任务 | 读取的 Skill |
| --- | --- |
| 工程设计、实现、重构、排错、多文件改动，以及执行另一会话中已批准的开发计划 | `t3-eng-workflow/SKILL.md` |
| PRD、纪要、周报、技术文档和对外文稿 | `t3-doc-workflow/SKILL.md` |
| 个人调研、学习计划、信息整理和轻量脚本 | `t3-personal-workflow/SKILL.md` |

用户要求执行已有方案时，先核对该方案和目标工作区，直接进入编码委派。若方案尚有需要用户拍板的关键选择，才回到相应规划步骤。简单问答、意图清楚的微小单点编辑或明确要求主控直接处理的任务可直接完成。

## 分发与交付

首次委派前调用一次 `orchestrator_capabilities`。使用 T3 的 `delegate_task` 并显式传目标 provider、模型和推理选项。实现和各轮独立审查各有自己的子会话。按 `[阶段/Provider] 任务名` 命名，任务首行写 `[T3 Workflow | Stage: ... | Role: ...]`。例如编码使用 `[Coding/Codex]`，两路审查分别使用 `[Review/Codex]` 和 `[Review/AGY]`。

由实际主控向用户交付结果，并附已运行阶段、实际模型及 T3 返回的子会话链接。个人编排和运行痕迹保存在 T3 与本机个人配置中。
