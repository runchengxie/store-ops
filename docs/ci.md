# Continuous integration

[简体中文](zh-CN/ci.md)

CI selects check families from the complete local Git diff, then reports one aggregate **CI result**. Documentation and review-metadata checks always run. Checks not relevant to a change are intentionally skipped; a selected check that fails, is cancelled or is unexpectedly skipped makes the aggregate fail. Repository protection settings are not changed by this policy; use the aggregate name if configuring a required check later.

| Change | Selected checks |
| --- | --- |
| Root README/agent instructions, Markdown/images under docs, review checkpoint | Documentation links and checkpoint structure; no application dependency installation |
| Frontend source, styles, fixtures or browser tests | Existing frontend type checks, regression tests, audit, demo and production builds |
| Backend source/tests | Ruff, complete server tests and complete business tests |
| Backend core/services or backup/migration/layout/config tests | Backend checks plus Linux export and Windows restore |
| Go supervisor or its Python bridge/control consumers | Existing Linux/Windows Go tests, vet, builds and Windows cross-build; Python consumers also select backend checks |
| Workflow files, dependency manifests/locks, runtime version, other/unclassified paths | Every check family and the full Python matrix |

Ordinary backend changes use Linux/Python 3.11 and Windows/Python 3.12. Weekly full CI (Monday 02:23 UTC), manual CI, CI/dependency changes and release validation use Linux and Windows with both Python 3.11 and 3.12. macOS application CI remains disabled; this change does not expand the support claim.

PR selection uses the merge base and branch head. Main pushes use the event's complete before/after range. Rename/deletion paths are included; selection does not rely on GitHub's path-filter file cap. If a comparison cannot be derived, select the full suite. Unknown paths and runtime Markdown templates are never treated as ordinary documentation.

## Workflows and release gates

- `ci.yml` runs for every PR and main push, plus weekly/manual runs. It does not use top-level path filters, so the aggregate is always reported.
- `supervisor.yml` is reusable and manually runnable. CI calls it when selected, preventing duplicate supervisor runs on the same PR/push.
- `release.yml` calls full CI before resolving the bundled Agent or building/publishing packages. The reusable CI checks the caller's ref. Changing CI does not itself publish a release.
- `pages.yml` keeps its existing documentation/demo publication triggers. Publication is separate from PR validation.

Workflow, job and explicit step titles are English. Logs and comments may retain their existing language. Existing test commands, audit severity, UTF-8 settings and test timeouts remain in effect; fewer irrelevant runs do not mean weaker assertions.

## Check routing locally

From the repository root, without application dependencies:

```bash
python -m unittest discover -s scripts -p 'test_ci_*.py' -v
python scripts/check-docs.py
```

`scripts/ci_changes.py` contains the routing rules and aggregate contract. Its tests cover docs-only and code changes, mixed/large path sets, safe fallback, Git ranges and required-job results. The metadata validator checks JSON/schema, full SHA format, a branch reference, an HTTPS URL without credentials and existing in-repository Markdown references. It does not fetch upstream or prove a checkpoint is the latest commit; use [upstream maintenance](upstream-sync.md) for freshness checks.

Run an Actions workflow linter after workflow changes. Confirm the actual remote job selection and results before merging; a workflow declaration is not proof it executed.
