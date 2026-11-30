# Operations and verification

[简体中文](zh-CN/operations.md)

## Preserve state

Keep the configured data directory, environment files and credential store out of Git. The source-layout migration preserves their contents; it does not make a backup for you. Inspect a backup before relying on it. Never publish raw store evidence or credentials with a test report.

Source frontend changes require `npm run build` in `src/client`. Backend changes require restarting the specific local service. Verify its PID and ownership first. The Windows stop helper checks this install's executable/command before stopping a PID. Do not kill unrelated listeners merely because they use port 8001.

No eMAG task is registered by the schedule preparation page. The generic Agent scheduler has a different execution path and requires a working Agent/model. This audit did not enable existing or new tasks.

## Checks used by the project

See [CI policy](ci.md) for path selection, ordinary/full matrices, release gates and the `CI result` aggregate. Documentation-only changes do not install application dependencies; weekly/manual/release runs retain the complete suite.

The independent upstream UI regressions are included in `npm run test:reliability`. For real-App browser checks, start `npm run dev:harness` in `src/client`, then run `npm run test:e2e:upstream` from a separate terminal. The browser runner defaults to `http://127.0.0.1:5199/`; set `IVYEA_HARNESS_URL` for an isolated alternate harness port. Set `CHROME_BIN` to an installed Chromium-compatible executable when `google-chrome` is not on PATH. It uses a temporary browser profile, synthetic APIs and a simulated terminal socket, not a live shell or production evidence. The checks cover 1440px and 390px viewports.

From `src/client`:

```bash
npm run typecheck
npm run test:i18n
npm run test:render
node scripts/check-errtext.mjs
npm run build
```

From `src/server`, using its Python environment:

```bash
python -m pytest tests -q --timeout=120 --timeout-method=thread
python -m pytest app/tests -q --timeout=180 --timeout-method=thread
ruff check .
```

On Windows, set `$env:PYTHONUTF8 = '1'` in PowerShell before running Python tests, matching CI. CI runs `tests` on Linux and Windows, and `app/tests` on Ubuntu only; macOS CI is temporarily disabled. The `app/tests` database-mode assertion checks POSIX permissions and does not validate Windows ACLs. Install test and MCP-test requirements to avoid dependency-based skips. The local evidence table records actual results, not inferred CI success. The real-component harness uses Vite on 127.0.0.1:5199; it replaces API responses with synthetic fixtures while rendering the production App tree. Never use synthetic fixtures as store evidence.

The client CI job runs `npm audit --registry=https://registry.npmjs.org` after `npm ci`, without a reduced severity threshold. From `src/client`, run the same audit command to check the installed dependency tree. This gate does not audit Python or Go dependencies. No coverage threshold, Python type-checking gate or dedicated source security scanner is configured. A configured gate is not evidence that a particular revision passed it. `uv pip check` checks installed Python dependency compatibility, not vulnerability status. Registry mirrors may not implement the npm audit endpoint.

Backend requirements set security floors of `pypdf>=6.21.4` for PDF parsing and `opentelemetry-api>=1.45.2` for FastAPI's tracing dependency. Updating source requirements does not upgrade an existing environment or restart a service. Apply dependency updates through the deployment's normal maintenance process, check the installed versions and rerun its dependency audit before claiming remediation. See the [pypdf advisory](https://github.com/advisories/GHSA-5849-834g-hvw5) and [OpenTelemetry advisory](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg).

## Known limits and external boundaries

- A run interrupted before receipt publication may leave only an older receipt. Inspect timestamps and referenced IDs.
- Platform API windows/timezones and invoice service periods are not interchangeable.
- The quality page displays the backend `stock_unknown` summary, including missing, malformed and negative stock values.
- Agent locale resources do not localize the entire workbench. `en-US` is not the saved language ID exposed by the language list.
- IvyeaAgent is an external installed dependency. This audit checks the repository's adapters and installed runtime version, not every upstream release or provider behavior.
- Binary packages and systemd changes require their own environment validation before deployment.

See [maintenance-audit.md](maintenance-audit.md) for the inspected commit/worktree context, findings, checks that ran and checks not executed.

From the repository root, `python scripts/check-docs.py` checks local file links in the maintained entry documents. It does not validate external URLs or heading anchors.

[Browser-assisted FBE checks](browser-checks.md)
