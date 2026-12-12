---
name: t3-eng-workflow
description: >-
  在 T3 Code 顶层对话切换工程模式，或处理工程设计、编码、排错、独立审查及执行已批准的开发计划。
  独立客户端和受委派的子会话直接完成分配的工作。
---

# T3 Code Engineering Workflow (`t3-eng-workflow`)

## 0. Before starting or resuming

Only the top-level T3 Code thread runs this workflow. Follow the [router](../../rules/t3-workflow-router.md) for mode selection, lead verification, user overrides, availability, quota and restoration. A mode-only request ends there. Both modes follow the same phases, approval gates, handoffs, isolation and limits below.

## 1. Lead and independent roles

The actual Lead coordinates and delivers. In **mixed mode** the default Lead and PM use Neon. In **6.3 Astra mode** the Lead and every child use the router's Astra target, including retries and re-reviews. Use the mixed targets below only in mixed mode.

| Mixed target | `providerInstanceId` | `model` | `options` |
| --- | --- | --- | --- |
| Neon | `antigravity` | `gemini-4-neon` | `{"thought_level": "high"}` |
| Grok high | `cursor` | `grok-4.7` | `{"reasoning_effort": "high"}` |
| Grok xhigh | `cursor` | `grok-4.7` | `{"reasoning_effort": "xhigh"}` |
| Opus | `cursor` | `claude-opus-5-5` | `{"effort": "medium"}` |
| 6.2 Astra | `codex` | `gpt-6.2-astra` | `{"reasoningEffort": "ultra"}` |

Use a fresh child per assignment even on the same model. Put the actual Provider in each prefix, including after a quota handoff. If an override makes two prefixes identical, use the distinct Astra stage names.

| Role | Mixed target | Mixed prefix | Astra prefix | `role` | `interactionMode` |
| --- | --- | --- | --- | --- | --- |
| PM framing when another model leads | Neon | `[Req-Review-PM/AGY]` | `[Req-Review-PM/Codex]` | `design` | `plan` |
| Requirement Tech Reviewer | Grok high | `[Req-Review-Tech/Cursor]` | `[Req-Review-Tech/Codex]` | `review` | `plan` |
| Planner | 6.2 Astra | `[Plan/Codex]` | `[Plan/Codex]` | `design` | `plan` |
| Scope / Anti-Overengineering | Neon | `[Plan-Review-Scope/AGY]` | `[Plan-Review-Scope/Codex]` | `review` | `plan` |
| Architecture & Standards | Grok xhigh / Opus | `[Plan-Review-Arch/<Provider>]` | `[Plan-Review-Arch/Codex]` | `review` | `plan` |
| Security & Edge Cases | 6.2 Astra | `[Plan-Review-Security/Codex]` | `[Plan-Review-Security/Codex]` | `review` | `plan` |
| Decision Arbiter | Opus | `[Decision/<Provider>]` | `[Decision/Codex]` | `design` | `plan` |
| Default / Core Coder | 6.2 Astra | `[Coding/Codex]` | `[Coding/Codex]` | `implementation` | `default` |
| Frontend / Small-Fix Coder | Grok high | `[Coding/Cursor]` | `[Coding-Scoped/Codex]` | `implementation` | `default` |
| Localized Fixer after review | Grok high | `[Fix/Cursor]` | `[Fix/Codex]` | `implementation` | `default` |
| Image Generator / Editor | 6.2 Astra | `[Image/Codex]` | `[Image/Codex]` | `design` | `default` |
| Reviewer A / Correctness & Final Acceptance | 6.2 Astra | `[Review/Codex]` | `[Review/Codex]` | `review` | `inherit` |
| Reviewer B / Standards & Maintainability | Grok high | `[Review/Cursor]` | `[Review-Standards/Codex]` | `review` | `inherit` |

## 2. Task Sizing & Isolation Guards

- **Trivial, clear-intent single-point edit** — the Lead may directly fix a comment or documentation typo, or adjust whitespace, when the edit leaves behavior, permissions, security, and images unchanged. This carve-out does not cover delivered code.
- **Image-only asset request** — delegate directly to **Image Generator** (`[Image/Codex]`) without running the full plan or code-review pipeline.
- **Small change with clear scope and no architectural impact** — skip Requirement Tech Review and use only Architecture & Standards for plan review. Keep Phase 2 user confirmation, scope-based coder delegation, dual code review and the applicable Phase 4 acceptance rule. If architectural impact emerges, reassess architecture and add the Scope and Security reviews so all three lenses cover the updated Plan.
- **Every other change** — run the full pipeline, including all three plan review lenses. Record the chosen review scope and reason in the Plan and trace.
- **Approved plan** (including from another thread) — verify the plan and target workspace, then enter Phase 3 directly. Dispatch the Core Coder, Frontend / Small-Fix Coder or both by scope, with the Phase 3 handoff for split work. Phase 4 still applies.

**Architecture & Standards in mixed mode.** Use Grok xhigh only for a small, clear-scope change with no architectural impact, even if all lenses run. For every other change, including medium-large or complex work and architectural impact discovered mid-way, use Opus with the router's quota chain. Upgrade this lens when the predicate changes.

**Isolation & loop caps**

- The Lead never self-reviews. Use a fresh `delegate_task` child for every review, re-review, or arbitration. Delegated children never spawn subagents.
- Give Plan Reviewers only the Requirement Brief and Plan body as evidence. Omit the Planner's reasoning and ask each child to evaluate only its assigned lens.
- Allow one Plan revision from review findings and one arbitration call per conflict batch. Resuming a quota-interrupted task continues the same call. Allow one targeted Plan re-review of the affected lens only if the arbiter marks the revision structural. Escalate to the user if a conflict remains open after a verdict or further work would exceed a cap.
- In Phase 4 allow one combined fix pass after both reviews and at most one fresh acceptance re-review by Reviewer A on a changed delivery version. Do not restart dual review. Arbitration cannot grant acceptance.

## 3. Standard Execution Pipeline

### Phase 1: Requirement Framing & Dual-Lens Review

1. **PM / Project Manager lens.** The default Lead frames goals, user value, explicit **In-Scope / Out-of-Scope**, constraints, and acceptance criteria. When another model leads, delegate PM framing to the mode's PM child. Ask the user concise questions about material business ambiguity.
2. **Technical feasibility.** Delegate to the Requirement Tech Reviewer to assess feasibility, codebase constraints, hidden coupling, costs, and alternatives.
3. Finalize the **Requirement Brief** using the Requirement Tech Reviewer's technical judgment directly. Escalate to the user if technical constraints shift scope or acceptance criteria, or the reviewer returns `Ask User`. Request separate Phase 1 confirmation only for unresolved business questions that affect scope.

### Phase 2: Plan Design & 3-Lens Parallel Plan Review

1. Give the finalized brief to the **Planner** for a Plan covering files, interfaces, edge cases, and verification. When splitting coding between the core and scoped coders, name each coder's files or modules, who owns each shared contract, and the types, APIs, props, or events the other coder will consume.
2. The Lead records the review lenses, architecture tier and rationale under §2 in the Plan and trace. Launch one fresh **Plan Reviewer** per applicable lens in parallel.
   - **Scope / Anti-Overengineering** checks the Plan against the brief for scope creep, needless abstractions, YAGNI violations, and goal drift.
   - **Architecture & Standards** checks architecture fit, module boundaries, contracts, conventions, and maintainability.
   - **Security & Edge Cases** checks authentication and authorization, injection, data safety, concurrency, state consistency, rollback, edge inputs, and regressions.
3. **Single-pass convergence.** Classify findings as `Agreed Must-Fix`, `Optional`, or `Conflicts`. Send conflicts together to the **Decision Arbiter** with the brief, Plan, and all reviews run (all three on the full pipeline). Give the Planner the agreed fixes and verdict for at most one revision.
4. **Human-in-the-Loop Gate (HITL).** Present the converged Plan, finalized scope, and at most one line per resolved trade-off. Obtain user confirmation before coding unless the user explicitly requested end-to-end execution without waiting.

### Phase 3: Coding Implementation

The Lead delegates implementation to independent coding children with the approved Plan, owned scope, and verification commands.

**Default isolation.** Sequential single-coder execution uses `isolation: "shared"`. Independent parallel branches or pull requests use `isolation: "worktree"`.

- **Default and core work** goes to `[Coding/Codex]`. This includes backend, architecture, complex multi-file changes, security, authentication, permissions, and critical state logic.
- **Scoped frontend or small fixes** may go to the Frontend / Small-Fix Coder, including React or TypeScript UI, CSS styling and animations, localized bugs, and fine-grained adjustments. For mixed frontend work, keep security, permission, and critical state changes with `[Coding/Codex]`.
- **Image assets** go to a separate `[Image/Codex]` child for generation or editing. The assigned coder integrates the finished assets. A coder encountering a mandatory escalation condition, such as a destructive migration or a change to scope or acceptance criteria, stops before acting and returns to the Lead for user confirmation.

**Coder handoff and integration**

1. Confirm file/module ownership, the shared-contract owner, and the interfaces from the Plan before splitting work. Sequential handoffs of coupled files use `isolation: "shared"`. Independent parallel branches or pull requests use `isolation: "worktree"`.
2. Each coder handing off supplies a **Handoff Summary** with (1) changed files, (2) exported and consumed interfaces/contracts, (3) constraints and invariants, and (4) verification commands and results. Give the receiving coder this summary.
3. `[Coding/Codex]` owns final integration, conflict resolution, and cross-boundary reconciliation for split work, both parallel worktrees and sequential handoffs. The Lead verifies the four-item handoff summaries and runs verification checks on the unified code before both reviewers inspect that version.

### Phase 4: Dual Independent Code Review & Codex Final Acceptance

Once checks pass on the integrated code, compute one `<version>` token and give that exact string to both reviewers and to Phase 5 traceability. Use SHA-256 for every content digest below; do not substitute another algorithm.

- **Clean Git tree:** the full `HEAD` SHA (`git rev-parse HEAD`).
- **Dirty Git tree:** `<HEAD SHA>:<sha256>:<sha256>`. The first digest is the SHA-256 hex of `git diff HEAD`, which covers staged and unstaged changes to tracked files. The second digest is the SHA-256 hex of a path-sorted manifest of untracked delivery files: for each file (sorted lexicographically by UTF-8 path), record `<mode> <content-sha256-hex> <UTF-8 path>\0`, where `<mode>` is the Git-style mode (`100644`, `100755`, or `120000` for symlinks) and `<content-sha256-hex>` is the 64-char SHA-256 hex of the file bytes (or symlink target bytes). When there are no untracked delivery files, hash the empty byte string.
- **Outside Git:** `nogit:<sha256>`, where the digest is the SHA-256 hex of the changed files using the same path-sorted `<mode> <content-sha256-hex> <UTF-8 path>\0` manifest.

Launch fresh Reviewer A and Reviewer B children in parallel against that same `<version>`. Neither reviewer may be the Lead, a coder, the fixer, or the other reviewer. Wait for both to return before consolidating Must-Fix findings.

- **Reviewer A (`[Review/Codex]`)** checks correctness, interface contracts and integration across coders, edge cases, regressions, and verification/test coverage. Require a verdict line in the form `Acceptance: Pass | Fail @ <version>`, choosing one verdict and citing the version inspected.
- **Reviewer B** checks architecture fit, coding standards, maintainability, and alignment with the brief. Its approval alone cannot grant acceptance. Reviewer A's pass never waives Reviewer B's Must-Fix findings.

Consolidate both reviewers' Must-Fix findings into the single §2 fix pass. Delegate localized non-image fixes to **Localized Fixer**, image rework to `[Image/Codex]`, and substantial or structural fixes to `[Coding/Codex]`. Refer unresolved disagreements to the arbitration rules below.

**Final acceptance.** Resolve both reviewers' blockers in every case. Require Reviewer A's `Acceptance: Pass @ <version>` on the final integrated version for structural rework or any of the following edits. A mode switch preserves prior triggers.

- **Mixed** — Cursor wrote or modified delivered code in any role, including a Cursor Lead.
- **6.3 Astra** — the Frontend / Small-Fix Coder, Localized Fixer or a Lead edited delivered code.

Reuse the first-round pass only for the exact same version. After any post-review edit to code, docs or assets, integrate, rerun checks and recompute `<version>`. On a changed version run the single fresh targeted acceptance review only if the gate applies. Report remaining blockers or missing required acceptance at the cap and escalate.

### Arbitration & Escalation Rules (Phases 1–4)

- **Authority.** The **Decision Arbiter** owns internal technical conflicts. Give it the competing options, constraints, and evidence. The current Lead follows the verdict in the Plan or implementation. The Phase 2 HITL gate still applies unless the user opted out.
- **Verdict & priority.** Return `Adopt / Reject / Ask User` and a one-line rationale per conflict. Rank decisions by Requirement In/Out-of-Scope & Acceptance Criteria > Security Hard Boundaries > Architecture & Standards > Simplicity.
- **Security exceptions.** Overriding a security finding for simplicity requires an explicit `risk accepted` verdict by actual Opus in mixed mode or the Astra arbiter in Astra mode. Otherwise return `Ask User`. Always escalate the risk, record the user's decision before proceeding and include it in the Phase 2 HITL summary.
- **Mixed mode Neon fallback.** The fallback arbiter must return `Ask User` on security exceptions. Escalate any scope, security or core architecture disagreement it arbitrates.
- **Mandatory user escalation.** Ask the user if the arbiter returns `Ask User`, if agreed scope, acceptance criteria or user-visible behavior would change, if a decision involves an irreversible or destructive action, an accepted security risk or a major cost shift, or if a conflict remains open at a loop cap.

### Phase 5: Final Synthesis & Traceability (current T3 lead)

- The current Lead alone reports to the user. Summarize changes with clickable file links, key decisions, findings addressed, verification results, and remaining risks.
- Prefix session titles with the distinct stage labels from §1. Use the actual provider and append the task name. Start each brief with `[T3 Workflow | Stage: ... | Role: ...]`.
- Append a compact **Agent 执行痕迹** list with each stage, actual provider, model, effort and the child `link` verbatim. Include the mode, plan review lenses, architecture tier and rationale. When acceptance ran, copy its verdict with the same `<version>` token defined in Phase 4. Keep traces in T3 and the reply, outside the Git repo.
- For a task-only override, follow the router's restoration steps even on cancellation or termination. Report pending verification accurately.
