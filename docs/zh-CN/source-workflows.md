# 技术与维护文档

[English](../source-workflows.md)

先看[安装](installation.md)、[配置](configuration.md)和[使用](usage.md)。根目录 README 负责介绍项目；运行和开发需要的命令、数据约定及限制，放在下面这些详细指南中。

| 想了解什么 | 去哪里看 |
| --- | --- |
| 源码与发行包目录、环境迁移和平台要求 | [安装](installation.md)、[目录布局](../repository-layout.md) |
| 数据目录、凭据、模型和配置优先级 | [配置](configuration.md) |
| 人工巡检命令、保存的凭据、离线回放和计划草稿 | [使用](usage.md) |
| 只读采集、本地批准和可选的单商品改价 | [能力边界](emag-capability-map.md)、[价格 API](emag-write-readiness.md)、[适配器边界](platform-adapters.md) |
| 费用与结算证据、经营报告 | [对账](fee-payout-reconciliation.md)、[飞书报告](feishu-reports.md) |
| 商品调研、本地检查流程和私有知识 | [调研](emag-market-research.md)、[检查流程](emag-playbooks.md)、[知识](operational-knowledge.md) |
| 前后端结构和架构决策 | [架构](architecture.md)、[决策记录](../decisions/README.md) |
| 验证、服务重启、依赖检查和备份 | [运维](operations.md)、[CI 规则](ci.md)、[安全](../security.md) |
| 上游审查基线和部署证据 | [上游维护](upstream-sync.md) |
| 任务监管与独立浏览器工具 | [Go 监管器](go-supervisor.md)、[外部工具](external-tools.md) |
| 参与开发、更新记录和历史验证 | [贡献说明](../contributing.md)、[更新记录](../changelog.md)、[维护审计](../maintenance-audit.md) |

源码位于 `src/client` 和 `src/server`；打包版本使用安装指南说明的内部布局。升级时必须保留原有配置和业务证据。上游发行包不等于本分支的发行版本，合并源码也不代表运行中的服务已经重新加载。

人工巡检应使用该安装对应的 Python 环境。离线回放需要已有快照；Windows 新采集需要已保存的 eMAG 凭据、平台权限和 IP 白名单，具体见使用与配置文档。确定性巡检命令不依赖打开的网页或模型。只读 MCP 令牌不能保存报告，本地报告写入需要文档中规定的写入权限。
