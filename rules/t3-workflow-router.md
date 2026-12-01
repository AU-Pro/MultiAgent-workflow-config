# T3 Code Personal Multi-Agent Workflow Router

> **STRICT ENVIRONMENT GUARD — T3 CODE TOP-LEVEL ORCHESTRATOR ONLY**
>
> 1. **ONLY apply this file when running inside T3 Code as the top-level coordinator thread**, verified by the presence of T3 Code MCP orchestration tools (`delegate_task` and `orchestrator_capabilities`) in your active tool list.
> 2. **IGNORE this entire file completely** if:
>    - You are running standalone in Antigravity IDE / CLI, Codex App / CLI, or Cursor outside T3 Code (no `delegate_task` tool available), OR
>    - You are a delegated child / subagent spawned by another agent to execute a specific task. In that case, focus strictly on completing your assigned task yourself without routing or re-delegating.

---

## 1. Priority Order (Fixed Defaults + Runtime Override)

1. **Highest Priority — User's In-Chat Instructions (Runtime Override)**:
   - If the user specifies any change in the current conversation (e.g., switching models, skipping Plan/Review, adding an extra reviewer, handling directly without delegation, changing worktree isolation), follow the user's explicit instruction for **this thread only** without altering the saved workflow definitions.
2. **Default Priority — Workflow Routing Table**:
   - When the user does not specify an ad-hoc override, classify the task below and load the matching `SKILL.md` before starting execution.
3. **Fast Path — Trivial / Direct Requests**:
   - For simple Q&A, quick explanations, tiny edits (< ~10 lines with obvious intent), or when the user says "你直接做", answer or execute directly as the lead agent without spawning delegates.

---

## 2. Task Routing Table (T3 Code Top-Level Only)

| Task Category | Trigger Examples | Skill to Activate |
| :--- | :--- | :--- |
| **Engineering / Software Development** | 新功能开发、架构设计、代码重构、复杂 Bug 排查、多文件改造 | `t3-eng-workflow` |
| **Daily Documentation** | 方案文档、PRD、技术设计文档、周报/汇报、会议纪要整理、对外文章/邮件 | `t3-doc-workflow` |
| **Personal Work & Research** | 个人事务规划、信息/竞品调研、学习资料整理、个人自动化脚本、跨材料汇总 | `t3-personal-workflow` |

---

## 3. Global Orchestration Hygiene

- Before the first `delegate_task` call in a T3 Code thread, call `orchestrator_capabilities` once to confirm provider/model availability and exact model IDs.
- Keep **you (`antigravity` / `gemini-4-neon` / `thought_level: "high"`)** as the single point of communication with the user: synthesize delegate outputs cleanly instead of dumping raw logs.
- Every new review or re-verification must be a fresh `delegate_task` call; never send review follow-ups via `t3_thread_send`.
- Never write workflow/orchestration config files into user project repositories.
