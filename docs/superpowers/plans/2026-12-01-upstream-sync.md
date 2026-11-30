# Selective upstream sync implementation plan

**Goal:** Review upstream through `e577721` and adopt compatible reliability fixes while preserving the eMAG-only product.

**Architecture:** Keep the explicit tool allowlist, existing workbench and stable data contracts. Port independent safety/logging and model-error behavior; record every other upstream decision.

**Tech stack:** FastAPI/Python, React/TypeScript/Vite, pytest, Node test runner, existing App/CDP harness.

**Spec:** [Review and scope decisions](../../upstream-review-20261201.md).

## Tasks and review focus

- [x] Inspect clean main `223d584`, remotes, worktrees and existing review baseline; fetch upstream `e577721` and isolate this task.
- [x] Reproduce missing test isolation/HTTP log safeguards with safe missing executables and synthetic tokens; apply compatible upstream fixes.
- [x] Reproduce swallowed model failures; preserve buffered evidence, mark failures and avoid follow-up generation. Check empty errors and provider labels/hints.
- [x] Validate actual App error rendering and computed styles at 1440px and 390px using synthetic SSE and an isolated browser profile.
- [x] Record all 15 upstream commit decisions and preserve prior exclusions.
- [x] Complete backend, frontend, lint and documentation checks; review the complete diff.
- [ ] Push to the verified user fork, create PR, verify checks against current main, merge, sync clean main and safely clean this task's branch/worktree.

## Validation ledger

- Backend safety/logging regressions: 20 passed after RED reproduction (9 failures, 1 pass before fixes).
- Model-error regressions: 2 failed before the handler, 2 passed after it. Review added a third regression reproducing trailing-event overwrite; all 3 now pass.
- Real App: 12 combinations of direct/reattached streams, normal close/trailing events/transport loss, and 1440px/390px viewports passed. Error text/hint has nonzero computed bounds; prior Markdown table stays rendered, stop control is absent and no unnecessary recovery request occurs.
- Final frontend reliability tests: 10 passed; Agent locale contract: 8 passed. Locked dependency installation audited 411 packages with no vulnerabilities. Final production build and TypeScript check passed after the review fixes.
- Ruff passed; development environment dependency compatibility passed (90 packages).
- First backend full run: 779 passed, 1 skipped, 1 encoding failure because invocation omitted required `PYTHONUTF8=1`; corrected full run: 780 passed, 1 skipped. Agent/platform integration consumers: 34 passed.
- TypeScript check and production frontend build passed. Vite reports existing large-chunk and mixed static/dynamic import warnings.
- Shared temporary-directory ACLs prevented the initial sandboxed pytest run and the first Vite build. Dedicated task temporary paths avoid modifying ACLs or shared files.
- Documentation link check passed (25 maintained entry points). No dependencies or thresholds changed. Full app/tests validation is delegated to the configured Ubuntu CI job; the local app/tests result above covers the affected Agent/platform consumers only.
- Full CI and delivery results are recorded on the task PR. Source baseline remains `223d584`; the PR head identifies the exact candidate under remote validation.
- Independent review found two Important issues (prior Markdown rendering and terminal failure behavior), reproduced before fixing. Re-review found no remaining Critical/Important issues. The reviewer's independent test attempt was blocked by sandbox child-process permissions; successful permitted runs above supply the execution evidence. React best-practices review: changes introduce no hooks, fetching waterfalls, component remounts or new rendering dependencies; provider error text remains plain text.
