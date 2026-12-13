# 2026 年 12 月 14 日上游审查

[English](../upstream-review-20261214.md)

本次在 36c9101 上接续[上次审查](upstream-review-20261201.md)，覆盖 [e577721 至 53c7d62](https://github.com/Hector-xue/IvyeaOps/compare/e577721...53c7d62)。每行覆盖一次合并及其引入的全部非合并提交，仍只启用 eMAG RO。

另将 IvyeaAgent 默认依赖从 v1.16.9 升至 v1.16.12（380ebf3），验证安装版本、打包入口和路由。本地源码和显式覆盖设置仍优先。CI 结果见集成 PR。本次未验证在线模型、升级现有安装或部署版本。

集成提交 [4380301](https://github.com/runchengxie/store-ops/pull/68) 的 CI 已通过。Windows 额外运行 app/tests 时，test_private_database 的 POSIX 权限断言在 36c9101 和本次分支都失败。Windows ACL 仍需单独验证。

| PR | 合并 | 普通提交数 | 取舍 |
|---|---|---:|---|
| [#174](https://github.com/Hector-xue/IvyeaOps/pull/174) | d1eaac8 | 14 | 排除店铺自动化、发布标签及本仓库没有的 MCP 清单。将来引入清单前须落实 ab3e1b0 和 c461f42 的脱敏要求。模型槽位迁移和外部执行器等旧配置能往返转换后再评估。 |
| [#175](https://github.com/Hector-xue/IvyeaOps/pull/175) | a7e692e | 3 | 排除卖家页面。设置卡片等本仓库保存流程在真实应用中通过验证后再评估。 |
| [#176](https://github.com/Hector-xue/IvyeaOps/pull/176) | 229ebe0 | 13 | 排除依赖其他平台的交叉验证、取消逻辑和监控清单。等 eMAG 适配器具备对应数据源契约后再评估状态和选择器。 |
| [#177](https://github.com/Hector-xue/IvyeaOps/pull/177) | f03338b | 39 | 排除其他平台的报告、审计、商品、OAuth 数据源及其修复。保留 src/server/conftest.py 的 IVYEA_HOME 隔离。离线技能库仍可能属于用户，不按路径后缀删除。视觉和移动端改动等真实应用测试覆盖后再评估。 |
| [#178](https://github.com/Hector-xue/IvyeaOps/pull/178) | 742c676 | 1 | 分块重试、缓存和资源保留暂缓。需用两个构建版本验证重试次数、旧资源过期和未保存内容保护。 |
| [#179](https://github.com/Hector-xue/IvyeaOps/pull/179) | da69478 | 38 | 排除已退役业务层。路由、服务、客户端和分层迁移等现有入口具备导入与 HTTP 兼容测试后再拆分。下项防护直接适配当前路由。 |
| [#180](https://github.com/Hector-xue/IvyeaOps/pull/180) | 5c8cc42 | 2 | 采用 1339efd，在 src/server 下的 app/core/system_paths.py、app/routers/agent_hub.py 和 app/agents/routers/{files,projects}.py 适配并补测试。管理员文件访问也受系统目录限制，保留普通目录导航及成员边界。排除上游发布标识。 |
| [#181](https://github.com/Hector-xue/IvyeaOps/pull/181) | f3f58ee | 17 | 排除商品、额度、主题、专属报告及相应 CI 修复。全局智能体路由和控制台改动等各适配器验证权限、模型选择和流式输出后再评估。 |
| [#182](https://github.com/Hector-xue/IvyeaOps/pull/182) | 53c7d62 | 6 | 排除数据源选择、主题默认值及发布元数据。移动布局等保留页面有真实应用验证后再评估。 |
