# Upstream reliability review implementation plan

> **For agentic workers:** Use `superpowers:executing-plans` to implement this plan task by task.

**Goal:** Adopt applicable reliability fixes from upstream `8083402..a4884f4` without restoring retired commerce integrations.

**Architecture:** Preserve the monitor and diagnostic API shapes. Discover installed systemd units in one read-only query and cache append-only Claude/Codex usage logs by file identity and byte offset. Keep deployment and migration separate from source changes.

**Tech Stack:** Python, FastAPI, pytest, Ruff.

**Spec:** User-authorized selective upstream review and repository `AGENTS.md`.

## Global constraints

- Exactly one enabled commerce adapter: eMAG RO.
- Preserve public API shapes, token accounting and Windows behavior.
- Do not scan real agent profiles or mutate production data in tests.
- No dependency, schema or locale changes.

## Review focus

- Missing or stopped services must not be confused.
- Reject unsafe unit names and preserve Windows' empty service list.
- Repeated log reads must not duplicate usage; partial final lines must remain readable.
- Truncation, replacement, malformed events and concurrent reads must not corrupt totals.
- Email masking must compose with existing credential masking.

## Task 1: Service discovery and diagnostic privacy

Files: `src/server/app/routers/monitor.py`, `src/server/app/services/diagnostics.py`, corresponding `tests/test_monitor_services.py` and `tests/test_diagnostic_bundle.py`.

- [x] Add regression tests for installed/stopped/missing units, custom names, query failure and email redaction.
- [x] Run the tests against the unchanged implementation and confirm failures.
- [x] Port the applicable upstream logic; run the affected tests and Ruff.

## Task 2: Incremental token log reads

Files: `src/server/app/services/token_jsonl.py`, `src/server/app/routers/monitor.py`, `src/server/tests/test_token_jsonl.py`.

- [x] Test append, repeated reads, incomplete/final lines, malformed events, truncation, replacement and concurrency.
- [x] Confirm the regression against the uncached implementation before implementing caching.
- [x] Add a bounded, locked file cache and adapt Claude/Codex scanners without changing output fields.
- [ ] Run token accounting and archive consumer tests; preserve timestamp semantics.

## Task 3: Review record and delivery

- [x] Record adoption/defer decisions for all 34 upstream commits in maintained documentation, update the review baseline and priority Chinese configuration docs.
- [x] Run backend tests, Ruff, docs links and applicable security/dependency checks; record actual results.
- [ ] Review the complete diff, open a PR against the user's fork, wait for required checks, merge and clean only this task's worktree.

## Execution ledger

- Source: `87999c3`; upstream: `a4884f4`.
- Native worktree creation failed because the task container is not a Git repository. Used the workspace-prescribed Git worktree fallback.
- Baseline: 51 token accounting, diagnostics and schedule tests passed. Sandboxed pytest hit Windows temporary-directory permissions; a normal-permission retry passed without ACL changes.
- Ruling: no UI redesign or Amazon/ASIN/Lingxing feature adoption; these conflict with the fork's explicit adapter boundary or existing presentation contracts.

- Review: reproduced and fixed hidden masked units and sequential-scan LRU thrashing. Admission now favors larger files and preserves equal-sized cached entries. Append-only rewrite limitations remain documented.

- Independent review: both Important findings reproduced RED and fixed GREEN; re-review found no outstanding Critical/Important items.
- Validation: full Windows `app/tests` run: 760 passed, 3 skipped, one existing POSIX database-mode assertion failed. The same assertion fails on unchanged `main` at `87999c3`. No skip, expectation or ACL change was made.
- Dependency checks: `uv pip check` passed for the 90-package development environment; pip-audit using OSV found no known vulnerabilities. The default audit service did not complete and was stopped before the OSV retry.
- No coverage threshold, Python type-check gate or dedicated source security scanner is configured. Frontend files and dependencies are unchanged.

- Full-suite comparison: unchanged main passed 747 tests with 1 skip; the upstream branch passed 766 tests with 1 skip. An earlier upstream-branch run had 765 passes and one intermittent supervisor cancellation result (`unknown` instead of `paused`). A separate controlled run on unchanged cancellation code reproduced a PermissionError reading the marker; the original historical exception was not captured.
- Independent sidefix #61 adds four bounded PermissionError read attempts (10/20/40 ms), retaining persistent-denial unknown and invalid-marker errors. New regressions were RED before and GREEN after; 40 affected tests and 30/30 controlled cross-process iterations passed, with no outstanding Important review findings. The sidefix is included in #60 for combined validation before either runtime update.
