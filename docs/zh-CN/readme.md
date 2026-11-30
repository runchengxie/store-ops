# store-ops

[English](../../README.md) · [项目文档](https://runchengxie.github.io/store-ops/zh-CN/) · [体验演示](https://runchengxie.github.io/store-ops/demo/)

一个运行在自己电脑或服务器上的工作台，帮你查看 **eMAG 罗马尼亚店铺**的数据，整理接下来要做的事。

## 能帮我做什么？

- 集中查看采集到的商品、订单、退货和发票数据。
- 找出已记录的问题，保存备注、商品文案草稿和处理计划。
- 核对导入的费用与结算资料，整理日报、周报。

演示使用虚构数据，刷新后重置。要查看自己的店铺，需要先配置采集或导入资料。

## 会不会直接修改我的店铺？

大部分流程只读取店铺数据，把工作记录保存在本地。批准一个本地方案，不会自动在 eMAG 执行。应用不会发布商品、修改库存或订单。[价格更新](emag-write-readiness.md)是单独的功能，默认关闭，必须明确批准。

报告取决于现有资料。成本估算不等于会计利润，也没有竞品销量数据。对话功能需要配置模型服务。

## 怎么开始？

先安装 Python 3.11+ 和 Node.js 20+，再按[安装指南](installation.md)操作。在 Windows 上下载或克隆源码后，从项目目录运行：

```powershell
powershell -NoProfile -File scripts/manage.ps1 -Action install
powershell -NoProfile -File scripts/manage.ps1 -Action start
```

安装脚本会准备依赖，也可能提供可选组件。Linux/macOS 的命令和已有安装的升级步骤都在安装指南中。上游项目的发行包不包含本分支的 eMAG 功能。

## 接下来去哪看？

- [配置店铺和外部服务](configuration.md)
- [使用工作台与采集数据](usage.md)
- [查看支持范围和限制](emag-capability-map.md)
- [技术说明、运维和开发](source-workflows.md)
- [查看上游更新处理到哪里](upstream-sync.md)

本项目基于 [Hector-xue/IvyeaOps](https://github.com/Hector-xue/IvyeaOps) 修改，目前只启用 eMAG 平台。使用 [AGPL-3.0](../license) 许可证。
