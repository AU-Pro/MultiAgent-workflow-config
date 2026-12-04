---
name: t3-personal-workflow
description: >-
  [T3 CODE ONLY — TOP-LEVEL ORCHESTRATOR ONLY] Personal multi-agent workflow
  for individual work tasks (research, planning, information synthesis,
  personal scripts/automation, study notes, standalone image requests). ONLY activate when running as the
  top-level coordinator inside T3 Code with `delegate_task` and
  `orchestrator_capabilities` tools available. NEVER activate in standalone
  Antigravity IDE/CLI, standalone Codex, standalone Cursor, or when running as a
  delegated subagent/child task.
---

# T3 Code Personal Work Workflow (`t3-personal-workflow`)

## 0. Mandatory Pre-Flight Guard (Must Check First)

- Verify that you are running inside **T3 Code** as the **top-level lead thread** and that `delegate_task` + `orchestrator_capabilities` are available in your tool list.
- If you are in a standalone client (Antigravity / Codex / Cursor outside T3 Code) OR a delegated child agent: **STOP using this skill immediately** and handle the request directly. If you are the T3 Code top-level lead and `delegate_task` is unavailable for an image generation or editing request, explain why and ask the user instead of generating images with AGY or Cursor.
- **Runtime Override Rule**: Any explicit instruction from the user in the current conversation overrides the defaults below for this thread only.

---

## 1. Default Role & Model Matrix

The router in `../../rules/t3-workflow-router.md` sets the default lead, explicit switches and quota handoffs. The active top-level agent coordinates this workflow after a switch. Delegate roles below keep their specified models.

Always call `orchestrator_capabilities` once per thread before the first `delegate_task` (and `search: "deepseek"` when resolving DeepSeek Harness).

| Role | Provider (`providerInstanceId`) | Model (`model`) | Options (`target.options`) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Default lead / Coordinator / User Comms** | `antigravity` | `gemini-4-neon` | `{"thought_level": "high"}` | 默认主控，可按全局路由切换：拆解个人目标、统筹节奏、最终汇总 |
| **Task Executor (重度执行 / 调研 / 个人脚本)** | `codex` | `gpt-6.2-sol` | `{"reasoningEffort": "ultra"}` | `role: "general"` 或 `"research"`：深度调研、数据整理、个人工具脚本执行、复杂对比分析 |
| **Image Generation (生图)** | `codex` | `gpt-6.2-astra` | `{"reasoningEffort": "ultra"}` | `role: "design"` 或 `"general"`。独立生图、任务配图或图片编辑均委派给独立子会话。禁用 AGY（含内置 `image-generator`）和 Cursor，不交给 `gpt-6.2-sol`。 |
| **Summary & Expression Optimizer (文字总结优化)** | `acpRegistry_deepseek_harness` | `["deepseek-official","deepseek-v4-pro"]` *(见下方备注)* | `{"reasoning_effort": "high"}` | `role: "review"` 或 `"general"`：长文浓缩、观点提炼、文字润色与结构化输出 |

> **DeepSeek 模型 ID 说明**：当前 T3 目录中 DeepSeek Harness 的 Pro 模型 ID 为 `["deepseek-official","deepseek-v4-pro"]`（显示名 `DeepSeek-V4-Pro`）。委派前先调用 `orchestrator_capabilities(search="deepseek")` 核验；若后续新增 `4.1-pro` 对应模型 ID，优先使用。

---

## 2. Standard Execution Pipeline

### Fast-Path Check (Keep Personal Tasks Lightweight)
- For any image generation or edit, even a single image, delegate directly to `[Image/Codex]` (`codex` / `gpt-6.2-astra` / `ultra`). Never generate it as Lead or use AGY's native `image-generator` or Cursor.
- Otherwise, answer quick questions, simple checklists, and trivial lookups directly. Delegate when the task benefits from deep execution/research or polished long-form summarization.

### Step 1: Scope & Plan (current T3 lead)
- Clarify the desired outcome (decision matrix, study note, personal script, research brief, action plan).
- Break down into at most 1-2 clean delegated steps; avoid unnecessary ceremony or Git worktree overhead.

### Step 2: Deep Execution & Image Generation
- Delegate heavy execution, thorough investigation, cross-checking, data processing, or personal utility scripting to `codex` / `gpt-6.2-sol` (`reasoningEffort: "ultra"`).
- Delegate any image generation or editing to **Image Generation** (`codex` / `gpt-6.2-astra` / `ultra`). Never assign it to `gpt-6.2-sol`, AGY, or Cursor.

### Step 3: Summary & Writing Refinement (`acpRegistry_deepseek_harness` / DeepSeek Pro)
- Whenever the final deliverable involves reading-heavy summaries, insights, structured notes, or written communications, pass the verified execution output to DeepSeek Pro (`reasoning_effort: "high"`) to distill key takeaways and polish readability without altering facts.

### Step 4: Final Synthesis (current T3 lead)
- Review accuracy and present an actionable, concise final result to the user.
- **Work Traceability (Session 留痕)**：Whenever delegates are invoked, use descriptive `title`s (`[Exec/Codex] ...`, `[Image/Codex] ...`, `[Polish/DeepSeek] ...`) and a 1-line `[T3 Workflow | Stage: ...]` brief header, and list the child thread `link`s at the end of your reply for easy session replay.
