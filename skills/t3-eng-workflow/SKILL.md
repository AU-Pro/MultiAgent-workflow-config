---
name: t3-eng-workflow
description: >-
  在 T3 Code 顶层对话中处理工程设计、编码、排错、独立审查或执行已批准的开发计划。
  默认及核心编码委派独立的 Codex Astra ultra（[Coding/Codex]）。范围明确的 React/TS 界面、样式动画或小修可交给 Cursor Grok 4.7 High（[Coding/Cursor]）。
  凡 Cursor 在任何角色编写或修改的交付代码均由 Codex 验收。独立客户端和受委派的子会话跳过此编排。
---

# T3 Code Engineering Workflow (`t3-eng-workflow`)

## 0. Mandatory Pre-Flight Guard (Must Check First)

- Verify that you are running inside **T3 Code** as the **top-level lead thread** and that `delegate_task` + `orchestrator_capabilities` are available in your tool list.
- If you are in a standalone client (Antigravity / Codex / Cursor outside T3 Code) OR a delegated child agent: **STOP using this skill immediately** and proceed with standard direct engineering work. If you are the T3 Code top-level lead and `delegate_task` is unavailable for an image generation or editing request, explain why and ask the user instead of generating images with AGY or Cursor.
- **Runtime Override Rule**: Any explicit instruction from the user in the current conversation (e.g., changing a model, skipping Plan/Review, skipping approval pause, working directly) overrides the defaults below for this thread only.

---

## 1. Default Role & Model Matrix

The [router](../../rules/t3-workflow-router.md) defines the three-target Opus 5.5 medium quota chain (Cursor Opus 5.5 medium → AGY Opus 5.5 medium → AGY `gemini-4-neon` `thought_level=high`) for the Decision Arbiter and for Architecture & Standards plan review on every change except a small, clear-scope change with no architectural impact. Call `orchestrator_capabilities` once per thread before the first `delegate_task`.

A target named after a role means the default shown in its row, even if that role has switched models.

| Role | Target (`providerInstanceId` / `model` / `target.options`) | Assignment |
| --- | --- | --- |
| **Default Lead / Coordinator / PM** | `antigravity` / `gemini-4-neon` / `{"thought_level": "high"}` | Coordinate and frame the PM view. If another model leads, delegate PM framing to a fresh `[Req-Review-PM/AGY]` child (`role: "design"`, `interactionMode: "plan"`). |
| **Requirement Tech Reviewer (需求技术审视)** | `cursor` / `grok-4.7` / `{"reasoning_effort": "high"}` | `[Req-Review-Tech/Cursor]`, `role: "review"`, `interactionMode: "plan"` |
| **Planner (方案设计)** | `codex` / `gpt-6.2-astra` / `{"reasoningEffort": "ultra"}` | `[Plan/Codex]`, `role: "design"`, `interactionMode: "plan"` |
| **Plan Reviewers (三视角方案评审)** | Scope / Anti-Overengineering → Default Lead target · Architecture & Standards uses one closed predicate (§2): `cursor` / `grok-4.7` / `{"reasoning_effort": "xhigh"}` (`[Plan-Review-Arch/Cursor]`) only for a small, clear-scope change with no architectural impact (范围明确且无架构影响的小改动); every other change — architectural impact known at intake or discovered mid-way, or any medium-large or complex change — uses `cursor` / `claude-opus-5-5` / `{"effort": "medium"}` through the router's 3-tier Opus quota chain (Cursor Opus 5.5 medium → AGY Opus 5.5 medium → AGY `gemini-4-neon` `thought_level=high`), titled `[Plan-Review-Arch/<Provider>]` · Security & Edge Cases → Planner target | One fresh child per applicable lens, in parallel. Use `[Plan-Review-Scope/AGY]`, `[Plan-Review-Arch/<Provider>]`, or `[Plan-Review-Security/Codex]`, each with `role: "review"`, `interactionMode: "plan"`. |
| **Coder (默认与核心编码实现)** | Planner target | `[Coding/Codex]`, `role: "implementation"`, `interactionMode: "default"` |
| **Frontend / Small-Fix Coder (前端与小修编码)** | `cursor` / `grok-4.7` / `{"reasoning_effort": "high"}` | `[Coding/Cursor]`, `role: "implementation"`, `interactionMode: "default"` |
| **Localized Fixer (评审局部问题修复)** | Frontend / Small-Fix Coder target | `[Fix/Cursor]`, `role: "implementation"`, `interactionMode: "default"` |
| **Image Generator (生图)** | Planner target | Fresh `[Image/Codex]` child, `role: "design"`, `interactionMode: "default"`. Delegate all image generation and editing here. Never use AGY (including its native `image-generator`) or Cursor for this role. |
| **Code Reviewer A (Codex 审查与最终验收)** | Planner target | Fresh `[Review/Codex]` child, `role: "review"` |
| **Code Reviewer B (Cursor 审查 · 规范与可维护性)** | Frontend / Small-Fix Coder target | Fresh `[Review/Cursor]` child, `role: "review"` |
| **Decision Arbiter (冲突裁决)** | `cursor` / `claude-opus-5-5` / `{"effort": "medium"}` | `[Decision/<Provider>]`, `role: "design"`, `interactionMode: "plan"` |

Follow the router for confirmed quota exhaustion. If a required target (including Grok high/xhigh or Codex acceptance) is missing, disabled, or exhausted and the router defines no fallback, name the affected role and ask the user how to proceed.

## 2. Task Sizing & Isolation Guards

- **Trivial, clear-intent single-point edit** — the Lead may directly fix a comment or documentation typo, or adjust whitespace, when the edit leaves behavior, permissions, security, and images unchanged. This carve-out does not cover delivered code.
- **Cursor edits in any role** — whenever Cursor writes or modifies any delivered code, in any role, the Phase 4 Codex final acceptance gate applies. That includes `[Coding/Cursor]`, `[Fix/Cursor]`, and a Cursor Lead making a direct edit to delivered code. Deliver only a version for which a fresh `[Review/Codex]` child returned `Acceptance: Pass @ <version>`.
- **Image-only asset request** — delegate directly to **Image Generator** (`[Image/Codex]`) without running the full plan or code-review pipeline.
- **Architecture & Standards tier (one closed predicate).** `[Plan-Review-Arch/Cursor]` on `cursor` / `grok-4.7` / `{"reasoning_effort": "xhigh"}` applies only to a small, clear-scope change with no architectural impact (范围明确且无架构影响的小改动). Every other change uses `cursor` / `claude-opus-5-5` / `{"effort": "medium"}` through the router's three-tier Opus quota chain (Cursor Opus 5.5 medium → AGY Opus 5.5 medium → AGY `gemini-4-neon` `thought_level=high`), titled `[Plan-Review-Arch/<Provider>]`. "Every other change" means any architectural impact, whether known at intake or discovered mid-way, or any medium-large or complex change. Record the chosen tier and reason in the Plan and trace.
- **Small change with clear scope and no architectural impact** — skip Requirement Tech Review. Plan review uses only `[Plan-Review-Arch/Cursor]` on Grok 4.7 xhigh. If this simplified flow discovers architectural impact mid-way, upgrade Architecture & Standards onto the Opus quota chain and add the remaining Plan Review lenses (Scope and Security) so the full 3-lens review runs. Keep the Phase 2 HITL gate, scope-based coder delegation, and dual code reviews.
- **Every other change** — run the full pipeline. Architecture & Standards uses the Opus quota chain under the closed predicate above. A small, clear-scope change with no architectural impact that still uses the full pipeline keeps Grok 4.7 xhigh for that lens only.
- **Approved plan** (including from another thread) — verify the plan and target workspace, then enter Phase 3 directly. Dispatch `[Coding/Codex]` and/or `[Coding/Cursor]` by scope, with the Phase 3 handoff for split work. Cursor code written on this path still requires Codex final acceptance.

**Isolation & loop caps**

- The Lead never self-reviews. Use a fresh `delegate_task` child for every review, re-review, or arbitration, even on the Lead's model. Delegated children never spawn subagents.
- Give Plan Reviewers only the Requirement Brief and Plan body as evidence. Omit the Planner's reasoning and ask each child to evaluate only its assigned lens.
- When the router's second-tier Neon fallback (Default Lead target) covers an Opus role, put `Role: <role> (degraded from Opus)` in the first-line header and the actual provider in the title.
- Allow one Plan revision from review findings and one arbitration call per conflict batch (a quota-exhaustion handoff under the router continues the same call). Allow one targeted Plan re-review of the affected lens only if the arbiter marks the revision structural. Escalate to the user if a conflict remains open after a verdict or further work would exceed a cap.
- In Phase 4, wait for both `[Review/Codex]` and `[Review/Cursor]` to return before consolidating first-round Must-Fix findings into at most one fix pass. Reviewer A's `Acceptance: Pass` never waives Reviewer B's Must-Fix findings. A first-round `Acceptance: Pass @ <version>` on an unchanged final delivery version completes acceptance without an extra Codex pass when every blocker from both reviewers is resolved. The one targeted fresh `[Review/Codex]` re-review is triggered only when post-review changes produce a new delivery version, and only when Cursor wrote or modified delivered code in any role or structural rework warrants review. If blockers remain after that re-review, report failure and escalate under the arbitration and user-escalation rules. Do not restart dual review. Arbitration cannot grant Codex final acceptance.

## 3. Standard Execution Pipeline

### Phase 1: Requirement Framing & Dual-Lens Review

1. **PM / Project Manager lens.** The default Lead frames goals, user value, explicit **In-Scope / Out-of-Scope**, constraints, and acceptance criteria. If the Lead has switched models, delegate PM framing to `[Req-Review-PM/AGY]`. Ask the user concise questions about material business ambiguity.
2. **Technical feasibility.** Delegate to `[Req-Review-Tech/Cursor]` (Grok 4.7 high) to assess feasibility, codebase constraints, hidden coupling, costs, and alternatives.
3. Finalize the **Requirement Brief** using the Requirement Tech Reviewer's technical judgment directly. Escalate to the user if technical constraints shift scope or acceptance criteria, or the reviewer returns `Ask User`. Request separate Phase 1 confirmation only for unresolved business questions that affect scope.

### Phase 2: Plan Design & 3-Lens Parallel Plan Review

1. Give the finalized brief to the **Planner** for a Plan covering files, interfaces, edge cases, and verification. When splitting coding between Codex and Cursor, name each coder's files or modules, who owns each shared contract, and the types, APIs, props, or events the other coder will consume.
2. The Lead selects the Architecture & Standards tier with the closed predicate in §2 and records the tier and reason in the Plan and trace. Launch one fresh **Plan Reviewer** per applicable lens in parallel.
   - **Scope / Anti-Overengineering** checks the Plan against the brief for scope creep, needless abstractions, YAGNI violations, and goal drift.
   - **Architecture & Standards** checks architecture fit, module boundaries, contracts, conventions, and maintainability.
   - **Security & Edge Cases** checks authentication and authorization, injection, data safety, concurrency, state consistency, rollback, edge inputs, and regressions.
3. **Single-pass convergence.** Classify findings as `Agreed Must-Fix`, `Optional`, or `Conflicts`. Send conflicts together to the **Decision Arbiter** with the brief, Plan, and all reviews run (all three on the full pipeline). Give the Planner the agreed fixes and verdict for at most one revision.
4. **Human-in-the-Loop Gate (HITL).** Present the converged Plan, finalized scope, and at most one line per resolved trade-off. Obtain user confirmation before coding unless the user explicitly requested end-to-end execution without waiting.

### Phase 3: Coding Implementation

The Lead delegates implementation to independent coding children with the approved Plan, owned scope, and verification commands.

**Default isolation.** Sequential single-coder execution uses `isolation: "shared"`. Independent parallel branches or pull requests use `isolation: "worktree"`.

- **Default and core work** goes to `[Coding/Codex]`. This includes backend, architecture, complex multi-file changes, security, authentication, permissions, and critical state logic.
- **Scoped frontend or small fixes** may go to `[Coding/Cursor]`, including React or TypeScript UI, CSS styling and animations, localized bugs, and fine-grained adjustments. For mixed frontend work, keep security, permission, and critical state changes with `[Coding/Codex]`.
- **Image assets** go to a separate `[Image/Codex]` child for generation or editing. The assigned coder integrates the finished assets. A coder encountering a mandatory escalation condition, such as a destructive migration or a change to scope or acceptance criteria, stops before acting and returns to the Lead for user confirmation.

**Codex–Cursor handoff and integration**

1. Confirm file/module ownership, the shared-contract owner, and the interfaces from the Plan before splitting work. Sequential handoffs of coupled files use `isolation: "shared"`. Independent parallel branches or pull requests use `isolation: "worktree"`.
2. Each coder handing off supplies a **Handoff Summary** with (1) changed files, (2) exported and consumed interfaces/contracts, (3) constraints and invariants, and (4) verification commands and results. Give the receiving coder this summary.
3. `[Coding/Codex]` owns final integration, conflict resolution, and cross-boundary reconciliation for split work, both parallel worktrees and sequential handoffs. The Lead verifies the four-item handoff summaries and runs verification checks on the unified code before both reviewers inspect that version.

### Phase 4: Dual Independent Code Review & Codex Final Acceptance

Once checks pass on the integrated code, compute one `<version>` token and give that exact string to both reviewers and to Phase 5 traceability. Use SHA-256 for every content digest below; do not substitute another algorithm.

- **Clean Git tree:** the full `HEAD` SHA (`git rev-parse HEAD`).
- **Dirty Git tree:** `<HEAD SHA>:<sha256>:<sha256>`. The first digest is the SHA-256 hex of `git diff HEAD`, which covers staged and unstaged changes to tracked files. The second digest is the SHA-256 hex of a path-sorted manifest of untracked delivery files: for each file (sorted lexicographically by UTF-8 path), record `<mode> <content-sha256-hex> <UTF-8 path>\0`, where `<mode>` is the Git-style mode (`100644`, `100755`, or `120000` for symlinks) and `<content-sha256-hex>` is the 64-char SHA-256 hex of the file bytes (or symlink target bytes). When there are no untracked delivery files, hash the empty byte string.
- **Outside Git:** `nogit:<sha256>`, where the digest is the SHA-256 hex of the changed files using the same path-sorted `<mode> <content-sha256-hex> <UTF-8 path>\0` manifest.

Launch fresh `[Review/Codex]` and `[Review/Cursor]` children in parallel against that same `<version>`. Wait for both to return before consolidating Must-Fix findings. Reviewer A's `Acceptance: Pass` never waives Reviewer B's Must-Fix findings.

- **Reviewer A (`[Review/Codex]`)** checks correctness, interface contracts and integration across coders, edge cases, regressions, and verification/test coverage. Require a verdict line in the form `Acceptance: Pass | Fail @ <version>`, choosing one verdict and citing the version inspected.
- **Reviewer B (`[Review/Cursor]`)** checks architecture fit, coding standards, maintainability, and alignment with the brief. This fresh reviewer shares the Cursor coder's model family. Its approval alone cannot release Cursor code.

Consolidate must-fix findings into the §2 fix pass. Delegate localized non-image fixes to **Localized Fixer** (`[Fix/Cursor]`), image rework to `[Image/Codex]`, and substantial or structural fixes to `[Coding/Codex]`. Refer unresolved disagreements to the arbitration rules below.

**Final acceptance.** This gate applies whenever Cursor writes or modifies any delivered code in any role, including `[Coding/Cursor]`, `[Fix/Cursor]`, and a Cursor Lead making a direct edit to delivered code. Deliver only the final integrated version for which a fresh `[Review/Codex]` child returned `Acceptance: Pass @ <version>`. Reuse a first-round `Acceptance: Pass @ <version>` only when the final delivery version still matches `<version>` exactly and all blockers from both reviewers are resolved. That match completes acceptance without an extra Codex pass. If any post-review edit changes the delivery version — code, docs, or assets from `[Fix/Cursor]`, `[Coding/Codex]`, or `[Image/Codex]` — integrate, rerun checks, and compute the new `<version>`. When that new `<version>` differs from the accepted one, use the one permitted targeted fresh `[Review/Codex]` acceptance re-review against it if Cursor edited delivered code in any role or structural rework warrants review.

### Arbitration & Escalation Rules (Phases 1–4)

- **Authority.** The **Decision Arbiter** owns internal technical conflicts. Give it the competing options, constraints, and evidence. The current Lead follows the verdict in the Plan or implementation. The Phase 2 HITL gate still applies unless the user opted out.
- **Verdict & priority.** Return `Adopt / Reject / Ask User` and a one-line rationale per conflict. Rank decisions by Requirement In/Out-of-Scope & Acceptance Criteria > Security Hard Boundaries > Architecture & Standards > Simplicity. Overriding a security finding for simplicity requires actual Opus (never the Neon fallback) to mark `risk accepted` explicitly, always triggers user escalation, and appears in the Phase 2 HITL summary; under the Neon fallback, return `Ask User` and have the Lead record the user's decision before proceeding.
- **Mandatory user escalation.** Ask the user whenever: (1) the arbiter returns `Ask User`; (2) agreed scope, acceptance criteria, or user-visible behavior would change; (3) a decision involves an irreversible/destructive action, an accepted security risk, or a major cost shift; (4) the Neon fallback arbitrates a scope, security, or core architecture disagreement; or (5) a conflict remains open at a loop cap.

### Phase 5: Final Synthesis & Traceability (current T3 lead)

- The current Lead alone reports to the user. Summarize changes with clickable file links, key decisions, findings addressed, verification results, and remaining risks.
- Prefix session titles with `[Req-Review-PM/AGY]`, `[Req-Review-Tech/Cursor]`, `[Plan/Codex]`, `[Plan-Review-Scope/AGY]`, `[Plan-Review-Arch/<Provider>]`, `[Plan-Review-Security/Codex]`, `[Decision/<Provider>]`, `[Coding/Codex]`, `[Coding/Cursor]`, `[Fix/Cursor]`, `[Image/Codex]`, `[Review/Codex]`, or `[Review/Cursor]`. Use the actual provider and append the task name. Start each brief with `[T3 Workflow | Stage: ... | Role: ...]`.
- Append a compact **Agent 执行痕迹** list with each stage, actual provider and model, and the child `link` verbatim. Include the Architecture & Standards tier and reason when run. When Codex acceptance ran, copy its verdict with the same `<version>` token defined in Phase 4 (e.g., `Acceptance: Pass @ <version>` for accepted code). Keep traces in T3 and the reply, outside the Git repo.
