# Upstream review: 2026-11-30

Reviewed range: [`8083402..a4884f4`](https://github.com/Hector-xue/IvyeaOps/compare/8083402a3235e77981de2c564a0645c23fda1f89...a4884f4dc76ed335d4b2389397b188f6b225e36e), 34 commits and 190 changed files. Fork source baseline: `87999c3`. This is a selective compatibility review, not a whole-product audit or adoption of upstream v1.13.14.

## Adopted

- `d42b7a5`: installed systemd service discovery, with one read-only query and optional validated unit names. Preserve the Windows empty-list behavior and response fields.
- `3fe5b2a`: incremental Claude/Codex usage scanning. The adaptation adds a file-size-aware cache bound, copy isolation, malformed-event recovery and same-size rewrite invalidation. It preserves cache-token accounting, dominant model selection and Codex timestamp behavior. Startup prewarming and the new UI loading skeleton are not adopted.
- `ad4e500`: the independent email-redaction change in diagnostic exports. Buyer-mail APIs, storage, credentials and send behavior are not introduced.

## Decisions for the remaining commits

| Commits | Decision and reason |
| --- | --- |
| `1d52df1`, `fdc48c8`, `5528421`, `dd455a6`, `14c4d4c` | Defer upstream navigation, theme and design-system replacements. The fork has a separate compact eMAG workbench. |
| `560fa40`, `ef036cf`, `b196057`, `8988eeb` | Do not port the ASIN, Lingxing profit/inventory, store and inbox feature chain. It requires integrations retired in this fork. |
| `301b8fc`, `71015c6`, `56f5408`, `b83c91f`, `64667c1`, `34053b0` | Do not add the Lingxing BI warehouse, UI or associated fixes without an eMAG data contract. |
| `ec90ad5`, `cb422c2` | Defer connection-center and business-automation redesigns. Existing configuration and schedules remain authoritative. |
| `5e3a88d` | The fix guards the new upstream automation API, which is absent here. Existing schedule routes and `schedules.list_tasks` already filter by principal/admin; their tests remain in validation. |
| `3983c03`, `dfc2e27` | Defer the broad mobile and terminal presentation changes coupled to the new design system. |
| `85fad10` | Do not import upstream screenshots or feature claims. The independent Markdown editor-preview fix remains a UI follow-up requiring real-App validation. |
| `dc9efbc` | No node_modules symlink is used by this task; retain the existing ignore contract. |
| `12c812d` | Existing fork Ruff rules already require S110 handling. Run the fork's gate rather than importing upstream-wide mechanical edits. |
| `6a742a6`, `8cc3712` | Sorftime/ASIN market fixes target retired code paths, not the eMAG adapter. |
| `1c5d4d6`, `d7eeffb` | Do not replace the fork's version identity with upstream release markers. |
| `adf3498`, `0542cbb`, `f5b075a`, `a4884f4` | Merge commits are covered by the source-commit decisions above, not merged wholesale. |

## Follow-ups and delivery boundary

The independent frontend follow-up adopts authenticated-login redirection, terminal date handling and xterm package consolidation from `d42b7a5`, plus Markdown preview rendering from `85fad10`. It has separate behavior and real-App browser checks. See [ADR 0066](decisions/0066-scoped-xterm-runtime.md) and [usage](usage.md). The broad upstream navigation and design-system replacements remain deferred.

No dependency, database, artifact schema, locale or commerce-provider contract changes are introduced. Token archive consumers retain the same record fields and accounting. The first log scan remains cold; no latency guarantee is inferred from upstream's measurements.

The PR's checks establish source validation. Merge, release, runtime restart and deployment are separate states; this document does not establish that an existing server adopted the changes.

## Independent validation finding

A Windows cross-process cancellation test intermittently returned `unknown`. A controlled run against unchanged cancellation code reproduced `PermissionError` while opening a newly published cancellation marker. [Fork #61](https://github.com/runchengxie/store-ops/pull/61) adds bounded read retries while preserving fail-closed behavior for persistent denial and invalid markers. This independent repair is included for combined validation in [fork #60](https://github.com/runchengxie/store-ops/pull/60); it is not an upstream feature adoption. No task is replayed and no ACL is changed.
