---
name: t3-doc-workflow
description: >-
  [T3 CODE ONLY — TOP-LEVEL ORCHESTRATOR ONLY] Personal multi-agent workflow
  for daily documentation tasks (PRDs, proposals, reports, meeting notes, tech
  writing, external comms). ONLY activate when running as the top-level
  coordinator inside T3 Code with `delegate_task` and
  `orchestrator_capabilities` tools available. NEVER activate in standalone
  Antigravity IDE/CLI, standalone Codex, standalone Cursor, or when running as a
  delegated subagent/child task.
---

# T3 Code Daily Documentation Workflow (`t3-doc-workflow`)

## 0. Mandatory Pre-Flight Guard (Must Check First)

- Verify that you are running inside **T3 Code** as the **top-level lead thread** and that `delegate_task` + `orchestrator_capabilities` are available in your tool list.
- If you are in a standalone client (Antigravity / Codex / Cursor outside T3 Code) OR a delegated child agent: **STOP using this skill immediately** and handle the request directly. If you are the T3 Code top-level lead and `delegate_task` is unavailable for an image generation or editing request, explain why and ask the user instead of generating images with AGY or Cursor.
- **Runtime Override Rule**: Any explicit instruction from the user in the current conversation (e.g., skipping outline confirmation, changing models, writing directly without delegation) overrides the defaults below for this thread only.

---

## 1. Default Role & Model Matrix

The router in `../../rules/t3-workflow-router.md` sets the default lead, explicit switches and quota handoffs. The active top-level agent coordinates this workflow after a switch. Delegate roles below keep their specified models.

Always call `orchestrator_capabilities` once per thread before the first `delegate_task` (and pass `search: "deepseek"` when resolving the DeepSeek Harness model ID).

| Role | Provider (`providerInstanceId`) | Model (`model`) | Options (`target.options`) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Default lead / Coordinator / User Comms** | `antigravity` | `gemini-4-neon` | `{"thought_level": "high"}` | 默认主控，可按全局路由切换：需求澄清、大纲定调、最终把关与交付 |
| **Execution / Research & Drafting** | `codex` | `gpt-6.2-sol` | `{"reasoningEffort": "ultra"}` | `role: "research"` 或 `"general"`：资料收集、代码/数据核查、结构化初稿撰写 |
| **Image Generation (文档配图 / 生图)** | `codex` | `gpt-6.2-astra` | `{"reasoningEffort": "ultra"}` | `role: "design"` 或 `"general"`。封面图、配图、插画等图片生成或编辑均委派给独立子会话。禁用 AGY（含内置 `image-generator`）和 Cursor，不交给 `gpt-6.2-sol`。 |
| **Writing Polish & Summary** | `acpRegistry_deepseek_harness` | `["deepseek-official","deepseek-v4-pro"]` *(见下方备注)* | `{"reasoning_effort": "high"}` | `role: "review"` 或 `"general"`：文字总结提炼、去 AI 味、表达润色、结构顺滑度优化 |

> **DeepSeek 模型 ID 说明**：当前 T3 目录中 DeepSeek Harness 的 Pro 模型 ID 为 `["deepseek-official","deepseek-v4-pro"]`（显示名 `DeepSeek-V4-Pro`）。委派前先调用 `orchestrator_capabilities(search="deepseek")` 检查；如果目录已新增 `4.1-pro` 对应模型 ID，则优先选用该 ID。若 DeepSeek Harness 不可用，向用户说明，不擅自替换。

---

## 2. Standard Execution Pipeline

### Phase 1: Audience, Goal & Outline Alignment (current T3 lead)
1. Identify the document's **audience**, **purpose**, **tone**, and **target format** (Markdown / doc / email / report).
2. For formal or long-form documents (PRD, proposals, technical articles): present a concise outline first and confirm direction with the user if scope is ambiguous. For short summaries / meeting notes with clear source materials, proceed directly.
3. Do **NOT** create Git worktrees or run software build/test pipelines unless the user explicitly asks.

### Phase 2: Deep Execution, Drafting & Document Images
- Delegate to **Execution Agent** (`codex` / `gpt-6.2-sol`, `reasoningEffort: "ultra"`) to:
  - Gather and verify facts from local files, codebases, logs, or materials provided by the user;
  - Organize structured arguments, tables, data points, and produce a thorough, accurate draft.
- Delegate any image generation or editing separately to **Image Generation** (`[Image/Codex]`, `codex` / `gpt-6.2-astra` / `ultra`). Never assign it to `gpt-6.2-sol`, AGY, or Cursor.

### Phase 3: Summarization & Prose Optimization (`acpRegistry_deepseek_harness` / DeepSeek Pro)
- Delegate to **Writing Polish Agent** (`acpRegistry_deepseek_harness`, `["deepseek-official","deepseek-v4-pro"]` or latest `4.1-pro` ID, `reasoning_effort: "high"`) with clear editorial instructions:
  - Preserve 100% of verified facts, numbers, and technical accuracy (never fabricate details);
  - Improve clarity, flow, executive summary quality, Chinese/English phrasing naturalness, and remove filler or robotic phrasing.

### Phase 4: Final Check & Delivery (current T3 lead)
- Cross-check the polished draft against the original verified facts and the user's requirements.
- Deliver the clean final version directly in chat (or write to the requested file path and link it).
- **Work Traceability (Session 留痕)**：Ensure delegated calls use descriptive titles (`[Exec/Codex] ...`, `[Image/Codex] ...`, `[Polish/DeepSeek] ...`) and a 1-line `[T3 Workflow | Stage: ...]` header in `task`, and append a compact list of the delegated child thread `link`s in your final reply so each agent's session can be reviewed directly.
