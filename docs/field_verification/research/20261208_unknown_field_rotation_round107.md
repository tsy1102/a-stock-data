# 未知字段轮动第 107 轮：排除 ELTDX scheme 标记

## 本轮结论

- `TDX-eltdx(适配层)::eltdx` 不是上游字段路径。固定的 `SOURCE_SCHEME` 将 `eltdx` 作为来源标签，采集器把它写入 raw 根级 `scheme`；4 份合格盘后 raw 中未出现对象键 `eltdx`，字符串 `eltdx` 仅在 `$.scheme` 各出现一次。
- 按 `disproved / not_field_schema_token` 保留该精确身份的审计记录，并从默认待破解队列移除。没有修改采集器、来源路由、scheme 元数据或字段映射。
- 其余五个长期裸名 `Count`、`key`、`relatecolumn`、`token`、`value` 因缺少完整路径或业务解释证据继续待核；本轮不猜义、不补采。

## 样本资格与补采边界

只读取 `MIN_CAPTURE_DATE=2026-10-15` 之后 49 个目录的必要 metadata，并仅打开 4 份同时满足目录与 `meta.data_date` 一致、根级和 ELTDX 来源阶段均为 `closed`、来源状态为 `ok`、逐源采集时刻在收盘后的 `raw_eltdx.json`：`20261110`、`20261124`、`20261130`、`20261202`。其余 45 个目录因缺少 raw/meta、来源阶段资料不足或采集时段/状态不合格而排除，未读取其 raw。

逐份 raw/meta 哈希、来源状态、采集时刻以及键和值命中路径见[结构审计表](20261208_eltdx_scheme_token_audit.csv)。四份样本的 `as_of_date` 均未确认；本轮结论只涉及项目写入的 JSON 路径结构，不把这些样本用于日频值碰撞或日期继承。

此前发生的盘中补采与请求偏差及其撤回处理，见[第 95 轮时点复核](20261208_capture_timing_evidence_review_round95.md)和[第 103 轮证据资格审计](20261208_unknown_field_rotation_round103.md)。本轮未发出网络请求，也没有盘前、盘中或非交易日样本进入收盘碰撞。

## 数量、版本与验收

- 日常待破解字段：**353 → 352**。
- 主字典版本：**17.8.85**。
- 注册表保留该精确身份和原状态快照；同步生成的未知字段视图已将它列入非字段标记，而非业务释义。
- `scripts/refresh_field_registry_projection.py --check`：通过；`scripts/gen_field_dict.py --check`：通过。
- 新增精确路径/证据哈希回归：`1 passed`。
- `scripts/run_offline_checks.ps1`：通过。Python 语法 322 个文件、mypy 297 个源文件、Black 303 个文件、AxData 摘要、数据访问、字典同步、canonical contract、注册表双重 parity 均通过；离线测试 **1,859 passed、1 skipped、52 deselected、12 subtests passed**（603.28 秒）。首次运行仅发现新增测试文件需 Black 格式化；修复后完整重跑通过。
- `git diff --check`：通过。`pyproject.toml` 没有配置 `[build-system]` 或项目构建目标，因此本轮按仓库规定执行完整离线维护验收，不另有包构建命令。
- 本轮不推送远端。
