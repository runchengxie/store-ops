# store-ops

[简体中文](docs/zh-CN/readme.md) · [Documentation](https://runchengxie.github.io/store-ops/) · [Try the demo](https://runchengxie.github.io/store-ops/demo/)

A workspace you run on your own computer or server to check an **eMAG Romania** store and plan what to do next.

## What can it help with?

- Review collected product, order, return and invoice data in one place.
- Find recorded problems and keep notes, product drafts and action plans.
- Compare imported fees and payouts, and prepare daily or weekly summaries.

The demo uses made-up data and resets when refreshed. To use your own store, set up collection or import your data first.

## What does it change in my store?

Most workflows read store data and save work locally. Approving a local plan does not carry it out on eMAG. The app does not submit listings or change stock or orders. [Price updates](docs/emag-write-readiness.md) are a separate feature that is off by default and requires explicit approval.

Reports depend on the available data. Cost estimates are not accounting profit, and competitor sales are not available. Chat features need a configured model service.

## Get started

Install Python 3.11+ and Node.js 20+, then follow the [installation guide](docs/installation.md). From a downloaded or cloned source checkout on Windows:

```powershell
powershell -NoProfile -File scripts/manage.ps1 -Action install
powershell -NoProfile -File scripts/manage.ps1 -Action start
```

The installer sets up dependencies and may offer optional components. Linux/macOS commands and upgrade instructions are in the installation guide. Upstream release downloads do not include this fork's eMAG changes.

## Where next?

- [Set up your store and integrations](docs/configuration.md)
- [Use the workspace and collect data](docs/usage.md)
- [Check supported features and limits](docs/emag-capability-map.md)
- [Technical guides, operations and development](docs/source-workflows.md)
- [See which upstream changes have been reviewed](docs/upstream-sync.md)

Forked from [Hector-xue/IvyeaOps](https://github.com/Hector-xue/IvyeaOps), with eMAG as the only enabled marketplace. Licensed under [AGPL-3.0](docs/license).
