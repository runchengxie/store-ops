# Upstream review: 2026-12-01

[简体中文](zh-CN/upstream-review-20261201.md)

The fork has selectively reviewed upstream through [`e577721`](https://github.com/Hector-xue/IvyeaOps/commit/e577721). This preserves the single eMAG RO adapter and the existing workbench. It does not adopt upstream v1.13.15 as a product or replace the fork's release identity.

Fork baseline: `223d584`. The [previous review](upstream-review-20261130.md) covered upstream through `a4884f4`, including its separate frontend follow-up. The new range [`a4884f4..e577721`](https://github.com/Hector-xue/IvyeaOps/compare/a4884f4...e577721) contains 15 commits and 52 changed files. At fetch time, Git reported 163 fork-only and 59 upstream-only commits. Selective ports do not establish merge ancestry, so that count is not a count of missing features and will not become zero after this review.

## Adopted

- From `83bbcc0`: suppress HTTP client DEBUG/INFO records that can contain token-bearing URLs, while retaining WARNING/ERROR records subject to the configured application level. This is not blanket redaction of arbitrary warning messages or historical logs.
- From `83bbcc0`: isolate tests from the live Agent HTTP address and prevent `ivyea self update/service-stop/service-start` subprocess control. Preserve the fork's stronger existing HOME/profile isolation and disabled auto-start. Extend command matching for quoted Windows paths. The guard covers direct argv and shell command words, not arbitrary nested scripts.
- From `0da740b`: scope application access-log assertions to the application logger, so HTTP client noise cannot satisfy them.
- From `9c365eb`: display explicit model error events in both direct and reattached streams via the shared turn reducer. Preserve text and Markdown rendering received before failure, show the provider label/hint, mark the turn failed and suppress follow-up generation. The fork also latches failure against trailing events and subsequent transport loss, preserving the error instead of entering recovery. Use a canonical English catalog fallback; provider text retains its supplied language. No result-card or chart subsystem is added.

## Remaining decisions

| Commits | Decision and reason |
| --- | --- |
| `99187c4`, `a181e32` | Do not replace the explicit tool allowlist with route-derived capabilities. That would change the fork's permission, local-approval and commerce-write contracts. The final upstream external-action restriction applies to that new dispatcher, which is absent here. |
| `0158e4f` | Do not restore retired market MCP registrations or import the upstream connection-center/approval-card changes. The fork has no `connections.py` service and retains its existing settings and eMAG approval flow. |
| `f793073`, `6665b65` | Capability-test event-loop fixes have no consumers without the capability subsystem. |
| `bec729d` | Do not copy capability-system ADRs or parameter-label changes for absent APIs. |
| `7aed54b`, `e0ba39c` | Do not add live-model capability evals, their new CI secrets, or chart deduplication. Keep deterministic fork tests and isolated App fixtures. |
| `6d9d070` | Defer result cards, file-rewinding chat and search-provider configuration. Cards depend on new backend/Agent contracts; file rewind needs an explicit preservation policy; search configuration is a separate settings feature. |
| `9c365eb` (remaining hunks) | Do not import Lingxing profit charts, capability ADRs or upstream feature claims. Only the independent error handler is adopted. |
| `861a6d0` | The report-provider change removes `skip_agent` from upstream report synthesis. The fork's explicit bridge has no such report/synthesis caller, so there is no matching call chain to repair. |
| `83bbcc0` (remaining hunks) | Capability eval fixture changes are not imported; existing fork Agent tests remain authoritative. |
| `c1fc208` | Keep the fork version rather than copying the upstream release marker. |
| `e577721` | Review the constituent commits above; do not merge the upstream feature branch wholesale. |

The previous decisions about Amazon, Lingxing, BI, navigation and theme replacements remain in force. Existing eMAG collection, fee reconciliation, Feishu reports, supervisor, private evidence and credentials are preserved. The separate Pinterest worktree is outside this task.

## Delivery and verification

See the [execution record](superpowers/plans/2026-12-01-upstream-sync.md) for checks against the task revision. No dependency constraints or artifact schemas change. Coverage, Python static typing and standalone security scans are not newly claimed; the configured checks and dependency audit remain the gates.

Source sync, merge and runtime deployment are separate states. Subsequent launcher inspection corrected the initial topology assumption: the local backend uses a separate release Python environment but loads the primary source checkout. Source updates alone did not establish a frontend rebuild or backend reload. Deployment requires separate runtime evidence; see [upstream maintenance](upstream-sync.md). The external Agent is a separate dependency.
