---
name: t3-eng-workflow
description: >-
  在 T3 Code 顶层对话中处理工程设计、编码、排错、独立审查或执行已批准的开发计划。
  按角色委派，编码使用独立的 Codex Astra ultra 子会话。独立客户端和受委派的子会话跳过此编排。
---

# T3 Code Engineering Workflow (`t3-eng-workflow`)

## 0. Mandatory Pre-Flight Guard (Must Check First)

- Verify that you are running inside **T3 Code** as the **top-level lead thread** and that `delegate_task` + `orchestrator_capabilities` are available in your tool list.
- If you are in a standalone client (Antigravity / Codex / Cursor outside T3 Code) OR a delegated child agent: **STOP using this skill immediately** and proceed with standard direct engineering work. If you are the T3 Code top-level lead and `delegate_task` is unavailable for an image generation or editing request, explain why and ask the user instead of generating images with AGY or Cursor.
- **Runtime Override Rule**: Any explicit instruction from the user in the current conversation (e.g., changing a model, skipping Plan/Review, skipping approval pause, working directly) overrides the defaults below for this thread only.

---

## 1. Default Role & Model Matrix

The [router](../../rules/t3-workflow-router.md) defines the three-target Opus 5.5 medium quota chain for every Opus role, including Requirement Tech Reviewer, Architecture & Standards Plan Reviewer, and Decision Arbiter. Call `orchestrator_capabilities` once per thread before the first `delegate_task`.

A target named after a role means the default shown in its row, even if that role has switched models.

| Role | Target (`providerInstanceId` / `model` / `target.options`) | Assignment |
| --- | --- | --- |
| **Default Lead / Coordinator / PM** | `antigravity` / `gemini-4-neon` / `{"thought_level": "high"}` | Coordinate and frame the PM view. If another model leads, delegate PM framing to a fresh child on this target (`role: "design"`, `interactionMode: "plan"`). |
| **Requirement Tech Reviewer (需求技术审视)** | `cursor` / `claude-opus-5-5` / `{"effort": "medium"}` | `role: "review"`, `interactionMode: "plan"` |
| **Planner (方案设计)** | `codex` / `gpt-6.2-astra` / `{"reasoningEffort": "ultra"}` | `role: "design"`, `interactionMode: "plan"` |
| **Plan Reviewers (三视角方案评审)** | Scope / Anti-Overengineering → Default Lead target · Architecture & Standards → Requirement Tech Reviewer target · Security & Edge Cases → Planner target | Three independent children in parallel, each with `role: "review"`, `interactionMode: "plan"`. |
| **Coder (编码实现)** | Planner target | `role: "implementation"`, `interactionMode: "default"` |
| **Image Generator (生图)** | Planner target | Fresh child, `role: "design"`, `interactionMode: "default"`. Delegate all image generation and editing here. Never use AGY (including its native `image-generator`) or Cursor for this role. |
| **Code Reviewer A (Codex 审查)** | Planner target | Fresh child, `role: "review"` |
| **Code Reviewer B (AGY 审查)** | Default Lead target | Fresh child, `role: "review"` |
| **Decision Arbiter (冲突裁决)** | Requirement Tech Reviewer target | `role: "design"`, `interactionMode: "plan"` |

Follow the router for confirmed quota exhaustion. If a required target is missing or disabled and the router provides no fallback, name the affected role and ask the user how to proceed.

## 2. Task Sizing & Isolation Guards

- **Trivial, clear-intent single-point edit** (no image generation or editing, and no permission, security, or user-visible behavior change) — handle directly as Lead.
- **Image-only asset request** — delegate directly to **Image Generator** (`[Image/Codex]`) without running the full plan or code-review pipeline.
- **Small/medium change with clear scope and no architectural impact** — skip Requirement Tech Review and use only the Architecture & Standards Plan Reviewer. Keep the Phase 2 HITL gate, Coder delegation, and dual code reviews.
- **Standard / complex change** — run the full pipeline below.
- **Approved plan** (including from another thread) — verify the plan and target workspace, then enter Phase 3 directly with `[Coding/Codex]`.

**Isolation & loop caps**

- The Lead never self-reviews. Use a fresh `delegate_task` child for every review, re-review, or arbitration, even on the Lead's model. Delegated children never spawn subagents.
- Give Plan Reviewers only the Requirement Brief and Plan body as evidence. Omit the Planner's reasoning and ask each child to evaluate only its assigned lens.
- When the router's second-tier Neon fallback (Default Lead target) covers an Opus role, put `Role: <role> (degraded from Opus)` in the first-line header and the actual provider in the title.
- Allow one Plan revision from review findings and one arbitration call per conflict batch (a quota-exhaustion handoff under the router continues the same call). Allow one targeted Plan re-review of the affected lens only if the arbiter marks the revision structural. Escalate to the user if a conflict remains open after a verdict or further work would exceed a cap.

## 3. Standard Execution Pipeline

### Phase 1: Requirement Framing & Dual-Lens Review

1. **PM / Project Manager lens.** The default Lead frames goals, user value, explicit **In-Scope / Out-of-Scope**, constraints, and acceptance criteria. If the Lead has switched models, delegate PM framing to `[Req-Review-PM/AGY]`. Ask the user concise questions about material business ambiguity.
2. **Technical feasibility.** Delegate to the **Requirement Tech Reviewer** to assess feasibility, codebase constraints, hidden coupling, costs, and alternatives.
3. Finalize the **Requirement Brief**. Adopt the **Requirement Tech Reviewer**'s technical judgment directly without spawning a redundant Opus arbiter; escalate to the user if technical constraints shift scope/acceptance criteria, the reviewer returns `Ask User`, or a Neon-fallback review raises a scope, security, or core architecture disagreement. Request separate Phase 1 confirmation only for unresolved business questions that affect scope.

### Phase 2: Plan Design & 3-Lens Parallel Plan Review

1. Give the finalized brief to the **Planner** for a Plan covering files, interfaces, edge cases, and verification.
2. Launch the **Plan Reviewers** in parallel, one fresh child per applicable lens.
   - **Scope / Anti-Overengineering** checks the Plan against the brief for scope creep, needless abstractions, YAGNI violations, and goal drift.
   - **Architecture & Standards** checks architecture fit, module boundaries, contracts, conventions, and maintainability.
   - **Security & Edge Cases** checks authentication and authorization, injection, data safety, concurrency, state consistency, rollback, edge inputs, and regressions.
3. **Single-pass convergence.** Classify findings as `Agreed Must-Fix`, `Optional`, or `Conflicts`. Send conflicts together to the **Decision Arbiter** with the brief, Plan, and all reviews run (all three on the full pipeline). Give the Planner the agreed fixes and verdict for at most one revision.
4. **Human-in-the-Loop Gate (HITL).** Present the converged Plan, finalized scope, and at most one line per resolved trade-off. Obtain user confirmation before coding unless the user explicitly requested end-to-end execution without waiting.

### Phase 3: Coding Implementation

Delegate to the **Coder** before editing implementation files. Supply the approved Plan, exact scope, and verification commands. Use `isolation: "shared"` for a single sequential implementation or `isolation: "worktree"` for independent parallel work or separate branches/PRs. When the work also requires generating or editing image assets, delegate asset creation/editing to a separate **Image Generator** (`[Image/Codex]`) child and have **Coder** integrate the finished assets rather than bundling image generation into `[Coding/Codex]` or doing it as Lead. If the Coder hits any mandatory escalation condition (such as a required destructive migration or scope/acceptance change), stop before executing it and return to the Lead for user confirmation.

### Phase 4: Dual Independent Code Review (Parallel)

Once the Coder's checks pass, launch **Code Reviewer A** and **Code Reviewer B** in parallel as fresh children. A checks correctness, edge cases, regressions, and test coverage. B checks architecture fit, maintainability, and alignment with the brief.

The Lead fixes localized non-image findings directly and reruns the relevant tests. Delegate any image generation or editing rework to **Image Generator** (`[Image/Codex]`). Send substantial or structural code fixes back to the **Coder**, then obtain a fresh review if warranted. Refer disagreements to the arbitration rules below.

### Arbitration & Escalation Rules (Phases 1–4)

- **Authority.** The **Decision Arbiter** owns internal technical conflicts. Give it the competing options, constraints, and evidence. The current Lead follows the verdict in the Plan or implementation. The Phase 2 HITL gate still applies unless the user opted out.
- **Verdict & priority.** Return `Adopt / Reject / Ask User` and a one-line rationale per conflict. Rank decisions by Requirement In/Out-of-Scope & Acceptance Criteria > Security Hard Boundaries > Architecture & Standards > Simplicity. Overriding a security finding for simplicity requires actual Opus (never the Neon fallback) to mark `risk accepted` explicitly, always triggers user escalation, and appears in the Phase 2 HITL summary; under the Neon fallback, return `Ask User` and have the Lead record the user's decision before proceeding.
- **Mandatory user escalation.** Ask the user whenever: (1) the arbiter returns `Ask User`; (2) agreed scope, acceptance criteria, or user-visible behavior would change; (3) a decision involves an irreversible/destructive action, an accepted security risk, or a major cost shift; (4) the Neon fallback arbitrates a scope, security, or core architecture disagreement; or (5) a conflict remains open at a loop cap.

### Phase 5: Final Synthesis & Traceability (current T3 lead)

- The current Lead alone reports to the user. Summarize changes with clickable file links, key decisions, findings addressed, verification results, and remaining risks.
- Prefix session titles with `[Req-Review-PM/AGY]`, `[Req-Review-Tech/<Provider>]`, `[Plan/Codex]`, `[Plan-Review-Scope/AGY]`, `[Plan-Review-Arch/<Provider>]`, `[Plan-Review-Security/Codex]`, `[Decision/<Provider>]`, `[Coding/Codex]`, `[Image/Codex]`, `[Review/Codex]`, or `[Review/AGY]`. Use the actual provider and append the task name. Start each brief with `[T3 Workflow | Stage: ... | Role: ...]`.
- Append a compact **Agent 执行痕迹** list with each stage, actual provider and model, and the child `link` verbatim. Keep traces in T3 and the reply, outside the Git repo.
