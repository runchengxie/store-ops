# Upstream maintenance

[简体中文](zh-CN/upstream-sync.md)

Use the [review checkpoint](../configs/upstream-review.json) to find unreviewed upstream changes. This fork selectively ports shared infrastructure and reliability fixes while keeping eMAG RO as its only enabled commerce adapter. GitHub's upstream `behind` count measures ancestry; it does not distinguish missing changes from adapted ports or deliberately excluded features.

The checkpoint currently records upstream `e577721`, integrated by fork commit `3d4e41e`. The [review record](upstream-review-20261201.md) links to earlier decisions. A zero unreviewed count means all commits through the fetched upstream tip have recorded decisions, not that every upstream feature is present. Deferred features remain deferred until explicitly revisited.

## Check for new changes

From the repository root in PowerShell:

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

The result is relative to the most recent successful fetch. Do not report a stale or failed fetch as proof of freshness. Use the actual reviewed commit as the range start, not fork `main`; selectively adapted patches need not be patch-equivalent to upstream commits.

## Review each update

For each new commit or independently reviewed set of hunks, record one decision:

| Decision | Required record |
| --- | --- |
| Adopted | Upstream commit, fork implementation/PR, affected contracts and validation |
| Excluded | Reason it does not apply, such as a retired integration or conflicting product scope |
| Deferred | Reason, remaining dependency or risk, and a condition for reconsideration |
| Unreviewed | Leave it after the checkpoint until a decision exists |

Revisit deferred work and earlier exclusions when their assumptions change, particularly for security and shared interfaces. A reviewed status is not permission to leave an important applicable defect unresolved. Keep outstanding work visible alongside the unreviewed count.

Review in an isolated task branch. Port compatible code, preserve the fork's boundaries, validate against current `main`, and merge through a PR. Advance `reviewed_through` only when every commit in the range has a recorded decision and the selected changes have passed their gates. Point `integration_commit` at the merged fork revision containing those decisions and changes. A metadata-only follow-up may record the final merge SHA without rerunning runtime deployment.

Prefer this process over merging everything and repeatedly deleting unwanted product code. A normal upstream merge is still an option if the shared product and file layout later converge enough to make it cheaper. Do not create an `ours`/no-op merge merely to clear `behind`: that records ancestry without checking the discarded content and can hide unfinished review from later merges. See the official [Git merge strategies](https://git-scm.com/docs/git-merge#_merge_strategies) and [revision ranges](https://git-scm.com/docs/git-rev-list).

## Track deployment separately

Keep three independent facts visible: the reviewed upstream commit, the fork integration commit, and the application revision actually built/restarted. A source merge is not a deployment receipt. A reported tag is also insufficient: the current health version helper reports a reachable Git tag and can retain an older tag name across newer source commits.

Before deployment, resolve the manager's working directory, loaded application source and data root. A Python executable under a `release` directory can still load the primary source checkout. Do not infer the application source from the executable path alone.

Store private deployment receipts under the configured project data directory, separate from source. Record the application source SHA, frontend artifact hashes, process restart evidence, health/authentication checks, configuration-preservation result, upstream checkpoint and backup location. Publish a `current` receipt only after verification; retain the dated receipt and rollback assets. Documentation-only updates do not require rebuilding unchanged application code. Future deployments must state their actual topology rather than assume a copied release layout.
