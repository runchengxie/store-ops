# Technical and maintenance guides

[简体中文](zh-CN/source-workflows.md)

Start with [installation](installation.md), [configuration](configuration.md) and [usage](usage.md). The root README is an introduction; these guides contain the commands, data contracts and limitations needed to run or develop the application.

| Topic | Guide |
| --- | --- |
| Source/bundle layouts, environment migration and platform prerequisites | [Installation](installation.md), [repository layout](repository-layout.md) |
| Data roots, credentials, models and settings precedence | [Configuration](configuration.md) |
| Manual audit CLI, saved credentials, offline replay and schedule drafts | [Usage](usage.md) |
| Read-only collection, local approvals and optional single-offer price writes | [Capability map](emag-capability-map.md), [price API](emag-write-readiness.md), [adapter boundaries](platform-adapters.md) |
| Fee/payout evidence and operating reports | [Reconciliation](fee-payout-reconciliation.md), [Feishu reports](feishu-reports.md) |
| Product research, local playbooks and private knowledge | [Research](emag-market-research.md), [playbooks](emag-playbooks.md), [knowledge](operational-knowledge.md) |
| Frontend/backend structure and architectural decisions | [Architecture](architecture.md), [ADRs](decisions/README.md) |
| Validation, service restarts, dependency checks and backups | [Operations](operations.md), [CI policy](ci.md), [security](security.md) |
| Upstream review checkpoints and deployment evidence | [Upstream maintenance](upstream-sync.md) |
| Supervisor and independent browser tools | [Go supervisor](go-supervisor.md), [external tools](external-tools.md) |
| Contributing, release history and previous verification | [Contributing](contributing.md), [changelog](changelog.md), [maintenance audit](maintenance-audit.md) |

Source lives under `src/client` and `src/server`. Frozen bundles use their documented internal layouts. Existing configuration and evidence must be preserved during upgrades. An upstream archive is not a release of this fork, and a source merge alone does not establish that a running service has reloaded it.

For manual audit commands, use the Python environment belonging to that installation. Offline replay needs an existing snapshot; a fresh Windows collection needs the saved eMAG credential, platform permissions and IP allowlisting described in usage/configuration. The deterministic audit CLI does not require an open browser or model. Read-scoped MCP tokens cannot save reports; local report writes require their documented write scope.
