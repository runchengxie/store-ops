# Upstream review for 14 December 2026

[简体中文](zh-CN/upstream-review-20261214.md)

From fork baseline 36c9101, review [e577721 through 53c7d62](https://github.com/Hector-xue/IvyeaOps/compare/e577721...53c7d62) after the [previous review](upstream-review-20261201.md). Each row covers the merge and all non-merge commits it introduced. The fork retains eMAG RO only.

Separately update the default IvyeaAgent dependency from v1.16.9 to v1.16.12 (380ebf3). Test the installer ref, frozen entry point and routes. Local source and explicit overrides still take precedence. CI results belong to the integrating PR. This review does not verify a live provider, upgrade existing installations or deploy a release.

Integration [4380301](https://github.com/runchengxie/store-ops/pull/68) passed CI. An extra Windows app/tests run failed the POSIX mode assertion in test_private_database on both 36c9101 and the integration branch. Windows ACLs still require separate verification.

| PR | Merge | Commits | Decision |
|---|---|---:|---|
| [#174](https://github.com/Hector-xue/IvyeaOps/pull/174) | d1eaac8 | 14 | Exclude automation, seller jobs, release tags and the absent MCP overview (ab3e1b0, c461f42). Require equivalent redaction before exposing any inventory. Defer model-slot migration and external runners until existing settings can round-trip. |
| [#175](https://github.com/Hector-xue/IvyeaOps/pull/175) | a7e692e | 3 | Exclude seller pages. Defer settings cards pending real-App validation of the fork’s save flow. |
| [#176](https://github.com/Hector-xue/IvyeaOps/pull/176) | 229ebe0 | 13 | Exclude multi-source comparisons, cancellation and watchlist changes tied to absent providers. Defer shared status and picker UI until the eMAG adapter has a matching source contract. |
| [#177](https://github.com/Hector-xue/IvyeaOps/pull/177) | f03338b | 39 | Exclude marketplace reports, audits, listing, OAuth providers and their fixes. Keep isolated IVYEA_HOME in src/server/conftest.py. Exclude stale skill deletion by path suffix because an offline library can still belong to the user. Defer visual and mobile changes pending harness coverage. |
| [#178](https://github.com/Hector-xue/IvyeaOps/pull/178) | 742c676 | 1 | Defer chunk retry, caching and asset retention together until a two-build test proves bounded recovery, old asset expiry and preservation of unsaved work. |
| [#179](https://github.com/Hector-xue/IvyeaOps/pull/179) | da69478 | 38 | Exclude retired business layers. Defer router, service, client and architecture migrations until import and HTTP compatibility tests cover each retained entry point. Adapt the following guard directly to current routers. |
| [#180](https://github.com/Hector-xue/IvyeaOps/pull/180) | 5c8cc42 | 2 | Adopt 1339efd and adapt tests to app/core/system_paths.py, app/routers/agent_hub.py and app/agents/routers/{files,projects}.py under src/server. Block system paths even for admin file access, preserve ordinary admin navigation and member containment. Exclude release branding. |
| [#181](https://github.com/Hector-xue/IvyeaOps/pull/181) | f3f58ee | 17 | Exclude listing, quota, themes, provider-specific reports and their CI fixes. Defer global Agent routing and console changes until local permissions, model selection and streaming work across adapters. |
| [#182](https://github.com/Hector-xue/IvyeaOps/pull/182) | 53c7d62 | 6 | Exclude provider selectors, theme defaults and release metadata. Revisit mobile layout only with real-App evidence on retained pages. |
