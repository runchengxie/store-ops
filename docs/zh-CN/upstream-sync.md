# 上游维护

[English](../upstream-sync.md)

用[审查基线](../../configs/upstream-review.json)判断还有哪些上游更新没有处理。本仓库选择性移植通用基础设施和可靠性修复，唯一启用的交易平台仍是 eMAG RO。GitHub 的 `behind` 统计的是提交祖先关系，无法区分尚未处理、已经改写移植和明确不需要的更新。

当前基线是上游 `e577721`，对应本仓库集成提交 `3d4e41e`。[审查记录](../upstream-review-20261201.md)链接了之前的取舍。待审查数为零，表示最新拉取范围内的提交都有处理决定，不表示所有上游功能都已引入；暂缓项目仍需保留为暂缓状态。

## 查看新更新

在仓库根目录运行 PowerShell：

```powershell
git fetch upstream
if ($LASTEXITCODE -ne 0) { throw 'Upstream fetch failed; freshness is unknown' }
$review = Get-Content configs/upstream-review.json -Raw | ConvertFrom-Json
git merge-base --is-ancestor $review.reviewed_through upstream/main
if ($LASTEXITCODE -ne 0) { throw 'Upstream history changed; review the checkpoint manually' }
$range = "$($review.reviewed_through)..upstream/main"
git rev-list --count $range
git log --reverse --oneline $range
```

结果以最近一次成功拉取为准。拉取失败时，不能拿旧状态证明已经最新。范围起点使用真正的上游审查基线，不使用本仓库 `main`；改写移植后的补丁不一定与上游完全等价。

## 每次审查怎么处理

每个提交或独立审查的改动部分，记录以下一种决定：

| 状态 | 必须记录的内容 |
|---|---|
| 已采用 | 上游提交、本仓库实现或 PR、受影响的接口和验证结果 |
| 不采用 | 不适用的原因，例如退役集成或产品范围不同 |
| 暂缓 | 原因、缺少的条件或风险，以及重新考虑的条件 |
| 未审查 | 继续留在基线之后，直到完成判断 |

前提变化时，要重新检查暂缓项目和以前的排除决定，尤其是安全问题与共用接口。已审查不代表可以忽略重要且适用的缺陷；未完成事项要与待审查数量一起展示。

在独立任务分支里审查、移植、验证，再通过 PR 合并。只有整个范围都有决定、选中的变更通过检查后，才能推进 `reviewed_through`。`integration_commit` 指向包含这些决定与变更的本仓库合并提交；最终合并 SHA 可以在只改元数据的后续提交中记录，无须因此重新部署运行代码。

目前优先使用这个流程，不建议先全量合并再反复删除不需要的产品代码。如果未来双方产品和目录结构重新接近，普通合并也可以重新评估。不要仅为清零 `behind` 做 `ours` 或空合并：这会在没有检查被丢弃内容的情况下写入祖先关系，可能让后续合并掩盖尚未完成的审查。参见 Git 官方的[合并策略](https://git-scm.com/docs/git-merge#_merge_strategies)与[提交范围](https://git-scm.com/docs/git-rev-list)。

## 部署状态单独记录

区分三件事：上游审查到哪、本仓库集成到哪、实际构建和重启的是哪个应用提交。源码合并不等于部署成功；健康接口里的标签也不能替代提交 SHA。当前版本辅助函数会显示可到达的 Git 标签，新提交运行后也可能继续显示旧标签。

部署前检查服务管理器的工作目录、实际应用源码和数据根目录。Python 可执行文件位于 `release` 下，不代表应用源码也复制在该目录；不能只根据解释器路径判断部署结构。

私有部署回执保存在项目配置的数据目录，包含应用提交 SHA、前端资源哈希、新进程证据、健康与鉴权检查、配置保留结果、上游审查基线及备份位置。验证通过后再发布 `current` 回执，同时保留带日期记录和回退资源。只改文档时，无须重新构建未变化的应用代码。以后每次部署都应记录实际结构，而不是假设存在独立源码副本。
