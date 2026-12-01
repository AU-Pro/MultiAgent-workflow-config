---
name: t3-eng-workflow
description: >-
  在 T3 Code 顶层对话中处理工程设计、编码、排错、独立审查或执行已批准的开发计划。
  按角色委派，编码使用独立的 Codex Astra ultra 子会话。独立客户端和受委派的子会话跳过此编排。
---

# T3 Code Engineering Workflow (`t3-eng-workflow`)

## 0. Mandatory Pre-Flight Guard (Must Check First)

- Verify that you are running inside **T3 Code** as the **top-level lead thread** and that `delegate_task` + `orchestrator_capabilities` are available in your tool list.
- If `delegate_task` is NOT present (e.g. standalone Antigravity / Codex / Cursor session) OR if you are a delegated child agent: **STOP using this skill immediately** and proceed with standard direct engineering work.
- **Runtime Override Rule**: Any explicit instruction from the user in the current conversation (e.g., changing a model, skipping Plan/Review, skipping approval pause, working directly) overrides the defaults below for this thread only.

---

## 1. Default Role & Model Matrix

The router in `../../rules/t3-workflow-router.md` sets the default lead, explicit switches and quota handoffs. The active top-level agent coordinates this workflow after a switch. Delegate roles below keep their specified models.

Always call `orchestrator_capabilities` once per thread before the first `delegate_task`.

| Role | Provider (`providerInstanceId`) | Model (`model`) | Options (`target.options`) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Default lead / Coordinator / User Comms** | `antigravity` | `gemini-4-neon` | `{"thought_level": "high"}` | 默认主控，可按全局路由切换，唯一对外与用户沟通的负责人 |
| **Planner (方案设计)** | `codex` | `gpt-6.2-astra` | `{"reasoningEffort": "ultra"}` | `role: "design"`, `interactionMode: "plan"` |
| **Plan Reviewer (方案复核)** | `cursor` | `claude-opus-5-5` | `{"effort": "high"}` | `role: "review"`, `interactionMode: "plan"` |
| **Coder (编码实现)** | `codex` | `gpt-6.2-astra` | `{"reasoningEffort": "ultra"}` | `role: "implementation"`, `interactionMode: "default"` |
| **Code Reviewer A (Codex 审查)** | `codex` | `gpt-6.2-astra` | `{"reasoningEffort": "ultra"}` | 新建独立子 Agent，`role: "review"` |
| **Code Reviewer B (AGY 审查)** | `antigravity` | `gemini-4-neon` | `{"thought_level": "high"}` | 新建独立子 Agent，`role: "review"` |
| **Decision Arbiter (关键决策)** | `cursor` | `claude-opus-5-5` | `{"effort": "high"}` | 中途技术分歧或 Review 意见冲突时介入裁决，`role: "design"` |

> If any target provider/model is unavailable or disabled in `orchestrator_capabilities`, report it to the user and ask how to proceed; do NOT silently substitute another provider/model.

---

## 2. Standard Execution Pipeline

### Phase 1: Requirement Framing (current T3 lead)
1. Understand the user's goal, inspect key repo context briefly if needed, and clarify any material ambiguity concisely before delegating.
2. Package a crisp, unambiguous engineering brief (goals, constraints, relevant files/modules, acceptance criteria).

### Phase 2: Architecture & Plan + Independent Plan Review
1. **Plan Design**: Call `delegate_task` to **Planner** (`codex` / `gpt-6.2-astra` / `reasoningEffort: "ultra"`, `role: "design"`, `interactionMode: "plan"`). Ask for a concrete implementation plan (files to change, interfaces, edge cases, verification plan).
2. **Plan Audit**: Once Planner finishes, call a fresh `delegate_task` to **Plan Reviewer** (`cursor` / `claude-opus-5-5` / `effort: "high"`, `role: "review"`, `interactionMode: "plan"`), passing the requirement brief + Planner's full plan. Ask it to check blind spots, over-engineering, risks, and missing edge cases.
3. **Human-in-the-Loop Gate (HITL)**:
   - Synthesize Planner's design and Cursor's review notes into a concise, structured plan.
   - Present it to the user for confirmation before coding starts (unless the user explicitly asked to execute end-to-end without waiting).

### Phase 3: Coding Implementation
If the user asks to execute an already approved plan, read the plan and enter this phase directly, including when the plan comes from another T3 thread. Create the `[Coding/Codex]` child before editing implementation files.
1. Once approved, call `delegate_task` to **Coder** (`codex` / `gpt-6.2-astra` / `reasoningEffort: "ultra"`, `role: "implementation"`).
   - Use `isolation: "shared"` for a single sequential implementation in the current checkout, or `isolation: "worktree"` when fanning out independent modules in parallel or when separate branches/PRs are desired.
   - Pass the approved plan, exact scope, and verification commands (tests / typecheck / lint) that Coder must run.

### Phase 4: Dual Independent Code Review (Parallel)
After Coder finishes and tests pass, launch **two fresh independent `delegate_task` reviewers in parallel** (never reuse Coder's thread):
1. **Reviewer A**: `codex` / `gpt-6.2-astra` (`reasoningEffort: "ultra"`, `role: "review"`) — focus on logic correctness, edge cases, regressions, and test coverage.
2. **Reviewer B**: `antigravity` / `gemini-4-neon` (`thought_level: "high"`, `role: "review"`) — focus on architecture fit, maintainability, requirements alignment, and subtle bugs.

Handling review findings:
- **Small / localized findings**: Fix them yourself directly as Lead and re-verify tests; do not spawn a new delegate for trivial fixes.
- **Substantial / structural findings**: Delegate fixes back to **Coder** (`codex` / `gpt-6.2-astra` / `ultra`), then run a fresh review pass if warranted.

### Phase 5: Mid-Stream Decision Escalation (As Needed)
Whenever a non-trivial design fork, trade-off, or disagreement arises between Planner/Coder/Reviewers:
1. Call `delegate_task` to **Decision Arbiter** (`cursor` / `claude-opus-5-5` / `effort: "high"`, `role: "design"`, `interactionMode: "plan"`), providing the competing options, constraints, and evidence.
2. Incorporate the arbiter's recommendation. If the decision materially changes product behavior or user-facing trade-offs, present the options and recommendation to the user for final approval.

### Phase 6: Final Synthesis & User Communication (current T3 lead)
- You are the sole voice reporting back to the user.
- Provide a concise summary covering: what changed (with clickable file links), key decisions made, review findings addressed, verification results, and any remaining risks or next steps.
- **Work Traceability (Session 留痕)**：
  - Ensure every `delegate_task` call in Phases 2–5 uses a descriptive `title` (`[Plan/Codex] ...`, `[Plan-Review/Cursor] ...`, `[Coding/Codex] ...`, `[Review/Codex] ...`, `[Review/AGY] ...`, `[Decision/Cursor] ...`) and starts its `task` brief with `[T3 Workflow | Stage: ... | Role: ...]` so sessions remain easy to identify in both T3 Code and underlying provider histories.
  - Append a compact **Agent 执行痕迹** list at the end of your final reply with each invoked stage, model, and verbatim child thread `link` (if available). Do not write trace files into the project's Git repo.
