# ADR 0066: One scoped xterm runtime

Date: 2026-11-30

## Context

TerminalLivePane used the deprecated `xterm` and `xterm-addon-fit` packages while other terminal consumers already used `@xterm/xterm` and its scoped addons. `xterm-addon-webgl` had no source consumer. Shipping both families duplicated terminal code and CSS.

## Decision

Use the already-declared `@xterm/xterm` and `@xterm/addon-fit` in TerminalLivePane, including the scoped CSS. Remove the three old packages through the package manager without upgrading the remaining dependency tree. Keep terminal input, resize, reconnection and websocket message contracts unchanged.

## Verification and cost

Typecheck and production builds validate addon compatibility. Real-App browser checks exercise input, fitted dimensions and disconnection/reconnection at desktop and mobile widths using a simulated socket. These checks do not establish compatibility with every terminal server or validate production sessions. There is no remaining old-package fallback.

Upstream source: [d42b7a5](https://github.com/Hector-xue/IvyeaOps/commit/d42b7a5).
