# ADR 0067: Select CI checks by change scope

Date: 2026-12-01

Status: Accepted for implementation under the user's CI maintenance request.

## Context

Every documentation-only PR previously installed application dependencies, built the frontend, ran four backend OS/Python combinations, executed all business tests and exercised cross-platform migration. Useful checks became an expensive default even when their consumers were unchanged. The separate Supervisor workflow also needed a consistent place in full release validation.

## Decision

Use a stdlib-only local Git diff selector, retaining all check families. Always run inexpensive documentation/metadata validation and report one fail-closed aggregate. Use two complementary backend environments for ordinary changes and the complete four-environment matrix weekly, manually, for CI/dependency/unknown changes and before release packaging. Call Supervisor through the main CI, with manual execution retained.

The user also requested English workflow/check titles. Keep job identifiers stable where possible, but give all explicit names English labels. Branch protection is outside this change; the aggregate can be required without depending on conditional matrix-job names.

## Alternatives

- Keeping the full suite on every change preserves coverage but wastes installation and runner time for unrelated edits.
- Top-level `paths-ignore` can omit the entire workflow and leave a required check pending; use conditional jobs instead.
- A third-party changed-files action adds a dependency and may use a capped API file list. The local diff handles all paths and both sides of renames. Failed diff discovery selects full CI.
- Removing Windows or migration coverage would lose important product checks. Retain them where relevant and in complete runs.

## Consequences

The routing policy becomes code that needs regression tests and review. New paths default to full checks rather than requiring an allowlist update to receive protection. The complete suite runs for this workflow-changing PR. Documentation-only changes should subsequently exercise only selection, docs/metadata and aggregate jobs. Full validation still costs time during scheduled runs and releases.
