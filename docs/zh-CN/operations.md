# 运维与验证

[英文权威版本](../operations.md)

## 保留状态

数据目录、环境文件和凭据不进入 Git。源码迁移保留内容，不代替备份；使用备份前需检查。测试报告中不要发布原始店铺资料或凭据。

前端修改需在 `src/client` 执行 `npm run build`。后端修改需重启明确识别的本地服务，先核对 PID 和归属。Windows 停止辅助脚本会检查本安装目录的可执行文件/command，不因进程占用 8001 就停止它。

eMAG 计划准备页不注册任务。通用 Agent 调度器是另一执行路径，需要可用 Agent/model。本次审计没有启用新旧任务。

## 项目检查

路径分流、普通／完整矩阵、发版门禁与 `CI result` 汇总检查见 [CI 规则](ci.md)。纯文档改动不安装应用依赖，每周、手动和发版前仍保留完整检查。

独立上游 UI 回归已包含在 `npm run test:reliability` 中。真实 App 浏览器检查需先在 `src/client` 启动 `npm run dev:harness`，再从另一个终端运行 `npm run test:e2e:upstream`。浏览器脚本默认访问 `http://127.0.0.1:5199/`，可用 `IVYEA_HARNESS_URL` 指定独立验证端口。若 PATH 中没有 `google-chrome`，用 `CHROME_BIN` 指向已安装的 Chromium 兼容浏览器。检查使用临时浏览器资料、合成 API 和模拟终端 socket，不连接真实 shell，也不产生业务证据。覆盖 1440px 和 390px 视口。

在 `src/client`：

```bash
npm run typecheck
npm run test:i18n
npm run test:render
node scripts/check-errtext.mjs
npm run build
```

在 `src/server` 使用相应 Python 环境：

```bash
python -m pytest tests -q --timeout=120 --timeout-method=thread
python -m pytest app/tests -q --timeout=180 --timeout-method=thread
ruff check .
```

Windows 上运行 Python 测试前，请先在 PowerShell 设置 `$env:PYTHONUTF8 = '1'`，与 CI 保持一致。CI 在 Linux 和 Windows 上运行 `tests`，仅在 Ubuntu 上运行 `app/tests`，macOS CI 暂时停用。`app/tests` 中的数据库权限断言检查 POSIX 文件权限，不能验证 Windows ACL。安装 test/MCP test requirements，避免依赖缺失导致 skip。实际执行结果以审计表为准，不从 CI 配置推断成功。127.0.0.1:5199 的组件 harness 用合成 API 渲染真实 App，不可作为店铺证据。

前端 CI job 在 `npm ci` 后运行 `npm audit --registry=https://registry.npmjs.org`，没有降低漏洞严重级别门槛。在 `src/client` 可运行同一命令，检查已安装的依赖树。该门禁不审计 Python 或 Go 依赖。项目没有配置覆盖率阈值、Python 类型检查门禁或专用源码安全扫描器。配置了门禁不能证明某个版本已经通过。`uv pip check` 检查已安装 Python 依赖的兼容性，不查漏洞。registry 镜像可能不支持 npm audit 接口。

后端依赖要求 PDF 解析使用 `pypdf>=6.21.4`，FastAPI 的 tracing 依赖使用 `opentelemetry-api>=1.45.2`，作为安全最低版本。修改源码 requirements 不会升级已有环境或重启服务。应通过相应部署的正常维护流程更新依赖，核对安装版本并重新运行漏洞审计，再确认修复完成。参见 [pypdf 公告](https://github.com/advisories/GHSA-5849-834g-hvw5)和 [OpenTelemetry 公告](https://github.com/advisories/GHSA-mf5v-w3w3-f6cg)。

## 已知限制

- 回执发布前中止可能只留下旧记录，需核对时间和引用 ID。
- 平台时区、订单窗口、发票服务期间不能混用。
- 资料质量页展示后端 `stock_unknown` 汇总，包含缺失、格式异常和负数库存。
- Agent locale 不覆盖整个工作台，语言列表保存 ID 不使用 `en-US`。
- IvyeaAgent 是外部依赖，本次验证本仓库 adapter 与已安装版本，不代表验证每个上游版本和模型服务。
- 二进制包和 systemd 修改在部署前需要相应环境验证。

检查范围、实际结果及未执行项见[英文审计记录](../maintenance-audit.md)。

在仓库根目录运行 `python scripts/check-docs.py`，检查维护入口文档中的本地文件链接。该检查不验证外部网址或标题锚点。

[浏览器辅助 FBE 核对](browser-checks.md)
