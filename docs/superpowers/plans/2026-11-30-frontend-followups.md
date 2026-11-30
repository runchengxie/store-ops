# Upstream frontend follow-ups

> Use `superpowers:executing-plans` for inline implementation and independent final review.

**Goal:** Adopt independent upstream preview, login, terminal date and xterm fixes without changing the eMAG workbench or API contracts.

**Architecture:** Reuse the existing safe Markdown renderer and scoped xterm packages. Keep login probing read-only and cancelable. Extract only the pure date formatter and preview-frontmatter transformation needed for behavior tests.

**Spec:** User's request to advance the remaining work and repository `AGENTS.md`.

## Constraints and review focus

- Preserve timestamps, editable content, stored Markdown and terminal websocket protocols.
- Empty, malformed and raw-HTML Markdown must remain safe; strip only complete frontmatter for presentation.
- Invalid terminal timestamps remain readable instead of displaying Invalid Date; retain browser-local display semantics.
- Anonymous/offline login probes must leave the form usable; late responses after unmount must not navigate.
- Verify the real App tree with synthetic fixtures on an isolated localhost port and browser profile.
- Keep existing package-script security policy, ACLs, credentials and production state unchanged.

## Tasks

1. Record baseline typecheck, existing tests and build. Reproduce login and Markdown preview behavior in the real App harness.
2. Add behavior regressions first; implement preview, cancelable authenticated login redirect and terminal date handling. Migrate TerminalLivePane to the already-installed scoped xterm packages, remove old packages after checking all callers.
3. Run affected and configured frontend checks, real-App browser regressions at desktop/mobile sizes and dependency audit. Update English/Chinese usage and changelog, with upstream attribution.
4. Independently review; submit to the user's fork, validate the final merge version, merge and clean only this task's resources.

## Ledger

- Source `cb9280e`; upstream independent fixes originate in `d42b7a5` and `85fad10`.
- Production ACL policy: user explicitly chose to retain current access and the unidentified SID. This task does not change ACLs.
- npm ci installed the locked tree. npm blocked esbuild's installation script under existing allowScripts policy; no script was approved. Build/harness use the installed same-hash esbuild binary via a process-local temporary path to avoid the known Windows integrity-level issue.

- Baseline: typecheck, i18n (8), reliability (5), render (2) and build passed. Real App showed authenticated `/login` remained in place and the Markdown preview rendered no strong element while exposing frontmatter.
- New helper tests failed before implementation; empty frontmatter exposed a body-truncation edge, fixed with complete-line delimiter matching. CRLF and later body separators are preserved.
- Independent review found late 401 responses could trigger the global redirect after unmount. A real-App regression reproduced target navigation; AbortSignal cleanup and submit-time cancellation fixed it without weakening the global interceptor. Re-review has no outstanding Important issues.
- Final local validation: production build, typecheck, demo typecheck, i18n (8), reliability (7), render (2), workbench (5), error-text and maintained-doc links passed. npm audit reports zero vulnerabilities. Real-App checks pass at 1440px and 390px, including direct 401/403/network states, late success/401, submit-time race, preview safety and terminal keyboard/fit/reconnect.
- Build retains existing mixed-import and large-chunk warnings; no warning limit or exclusion was changed. No backend source, schema, ACL, credential or business-data changes.
