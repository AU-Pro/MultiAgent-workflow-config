# T3 顶层会话的个人工作流

仅在本机 T3 Code 顶层对话、可调用 `orchestrator_capabilities` 和 `delegate_task` 时使用；若在 T3 Code 顶层对话中遇到生图任务但委派工具不可用，说明原因并询问用户，不由 AGY 或 Cursor 主控直接生图。接受其他 Agent 委派的子会话直接完成自己的任务。当前对话中用户指定的模型、步骤和交付范围优先。

## 由谁对话和分发

- 新会话默认由 AGY（`antigravity / gemini-4-neon`，`thought_level=high`）接需求、分发任务和汇总结果。主 Agent 以 T3 当前线程实际选中的 provider 和模型为准。
- 用户在选择器或对话里主动换主 Agent 时，由选中的 Agent 接手同一套工作流。若用户在对话中指定新主 Agent，通过 T3 支持的线程模型切换在下一轮接续。以实际运行记录确认切换，保留已批准的计划、现有子会话和未完成事项。
- 主模型额度耗尽时，优先使用用户当次指定的备用模型。Cursor Opus 5.5 medium（含已进入该接续链的 AGY Opus 5.5 medium）按下文专用规则接续。其他主模型采用 T3 的通用额度备用模型（本机默认 Codex `gpt-6.2-astra` / `medium`）。若主线程已停止，由 T3 或用户切换后接续。核对已有子任务与产物，从未完成步骤继续。
- 工程编码默认委派给独立的 `[Coding/Codex]`（`codex` / `gpt-6.2-astra` / `ultra`），核心逻辑和复杂改动由它负责，即使主控也是 Codex。范围明确的 React/TypeScript 界面、样式动画、小缺陷或细节调整可交给 `[Coding/Cursor]`，评审发现的局部非图片问题交给 `[Fix/Cursor]`，两者均用 `cursor` / `grok-4.7` / `high`。Codex 和 Cursor 分工时须交接接口和验证结果。凡 Cursor 在任何角色编写或修改了交付代码（包括 `[Coding/Cursor]`、`[Fix/Cursor]`，以及 Cursor 主控直接修改交付代码），最终集成版本须经独立的 `[Review/Codex]` 返回 `Acceptance: Pass @ <version>`。分发前核实目标可用性，无适用接续规则时说明受影响角色并询问用户。
- 工程、文档、个人任务中的生图和独立生图请求（生成或编辑图片，包括配图、海报、插画等视觉素材），一律委派给独立的 `[Image/Codex]` 子会话，使用 Codex `gpt-6.2-astra` / `ultra`。即使主控是 Codex 也须委派。除非用户在当前对话明确覆盖生图规则，禁用 AGY（含主控直接生图和内置 `image-generator`）及 Cursor。分发前核实目标可用性，不可用时说明原因并询问用户，禁止自行回退。

### Cursor Opus 5.5 medium 三级额度接续

凡明确指定 Cursor `claude-opus-5-5` / `effort=medium` 的角色均适用，包括选用该档的主控、冲突裁决，以及闭合判定选中 Opus 档的架构与规范评审。架构与规范只有一条闭合判定：`[Plan-Review-Arch/Cursor]`（`cursor` / `grok-4.7` / `reasoning_effort=xhigh`）只用于范围明确且无架构影响的小改动；其余改动——凡有架构影响（立项时已知或中途发现）或任何中大型、复杂改动——都从 Cursor Opus 5.5 medium 进入下面的三级额度接续，标题为 `[Plan-Review-Arch/<Provider>]`。简化流程中途发现架构影响时，将该视角升级到这条接续链，并补上范围与安全两个方案评审视角，跑满三视角评审。

- **一级降级**：T3 或 Cursor 明确报告对应额度用尽时，查询 `orchestrator_capabilities` 中 AGY（`antigravity`）实例的模型目录（有省略时按 `opus` 定向查询）。由 AGY 的 Claude Opus 5.5 medium 接续同一角色，模型 ID 和 medium 档位以目录为准（如 `thought_level=medium`，或明确标为 Medium 的型号）。
- **二级降级**：进入本链后，若目录查询成功但缺少精确目标，或 AGY 也明确报告 Opus 5.5 medium 额度用尽，则由 AGY `gemini-4-neon`（`thought_level=high`）接续同一角色；子任务首行的角色写作 `Role: <role> (degraded from Opus)`。若该兜底目标也不可用或额度耗尽，则停止并询问用户。
- **故障边界**：网络错误、登录失败、目录查询失败和普通限流按原故障处理，不触发降级。
- **子任务续接**：保留已有可用结果，只将剩余工作交给新建的独立子会话，沿用原角色与交互模式。因确认额度用尽触发的续接计入原次调用，不额外消耗重试或裁决上限。标题和交付记录填写实际执行的 Provider。

## 收到请求时

从同目录上一级的 `skills/` 读取下表对应的 `SKILL.md`。安装入口同时给出三个 Skill 的绝对目录，适用于没有 Skill 菜单的 Provider。

| 任务 | 读取的 Skill |
| --- | --- |
| 工程设计、实现、重构、排错、多文件改动，以及执行另一会话中已批准的开发计划 | `t3-eng-workflow/SKILL.md` |
| PRD、纪要、周报、技术文档和对外文稿 | `t3-doc-workflow/SKILL.md` |
| 个人调研、学习计划、信息整理、轻量脚本和独立生图请求 | `t3-personal-workflow/SKILL.md` |

用户要求执行已批准的方案时，先核对方案和目标工作区，直接进入编码阶段，按改动范围委派给 `[Coding/Codex]`、`[Coding/Cursor]` 或两者分工。若方案尚有需要用户拍板的关键选择，才回到相应规划步骤。主控可直接回答简单问题，或处理意图明确、不影响行为、权限、安全或图片的单点编辑，如改正注释或文档错字、调整空白。局部代码修复按工程 Skill 分派，编码阶段可用 `[Coding/Cursor]`，评审后的局部非图片修复用 `[Fix/Cursor]`。Cursor 主控直接修改交付代码时同样适用上面的 Codex 验收。涉及生图时，仍按上述规则委派 `[Image/Codex]`。

## 分发与交付

首次委派前调用一次 `orchestrator_capabilities`。使用 T3 的 `delegate_task` 并显式传目标 provider、模型和推理选项。实现和各轮独立审查各有自己的子会话。子会话按 `[阶段/Provider] 任务名` 命名，任务首行写 `[T3 Workflow | Stage: ... | Role: ...]`，具体阶段标题见对应 Skill。

由实际主控向用户交付结果，并附已运行阶段、实际模型及 T3 返回的子会话链接。个人编排和运行痕迹保存在 T3 与本机个人配置中。
