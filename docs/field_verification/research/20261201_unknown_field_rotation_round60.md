# 未知字段轮动第 60 轮：东财 reportapi 两条路径的信息量复核

## 目标与范围

复核 R58 来源身份清理后仍处于 `unverified` 的两条真实 reportapi 路径：`reports::emIndustryCode` 与 `reports::orgType`。目标是先判断保留期样本是否提供可破解变化，再查官方页面能否支持精确释义；不把字段名线索、恒定值或其他接口的同名路径当作定案。

## 采集链路与样本资格

项目 `stock_common/sc_datasource/_financials.py::get_reports()` 请求 `https://reportapi.eastmoney.com/report/list`，将响应 `data` 记录直接返回。该适配器没有重命名或派生这两个字段。按 `scripts/capture_retention.py::MIN_CAPTURE_DATE`（2026-10-15）起，逐批核对目录日等于 `meta.data_date`、`meta.sources.reports.ok=true`、raw 存在 `stocks` 对象。共 **26 个合格批次**，全部含 20 个请求标的；2026-10-15 响应没有研报，其他 25 批共 **10,301 条记录**。没有不合格批次。

逐批的目录/元数据日期、状态、标的数、记录数、字段值计数及 raw/meta SHA-256 见[批次审计表](20261201_r60_reports_fields_batch_audit.csv)。该表规范 LF SHA-256：`c1d5628c303cbb329eea8ccdf9bae17ab320991c6f9aacaa7f47e0e1a6c1d48f`。

## 逐字段观察

| 精确来源路径 | 有值记录 | 空白/缺失记录 | 非空唯一值 | 保留样本结论 |
|:--|--:|--:|:--|:--|
| `reports::emIndustryCode` | 0 / 10,301 | 10,301 / 10,301 | 无 | 所有记录均显式返回空字符串，当前为 `all_missing_or_blank` |
| `reports::orgType` | 10,301 / 10,301 | 0 / 10,301 | `white`（10,301 次） | 当前为 `constant_value`，无枚举变化 |

所有记录都包含这两个键；观察只描述实际响应值，不代表接口字段的永久状态。`publishDate` 等研报日期是记录自身业务日期，不用于推断这两个字段的含义或日期。

## 官方资料核查与边界

检索东方财富[研报中心](https://data.eastmoney.com/report/)和[个股研报](https://data.eastmoney.com/report/stock.jshtml)、[行业研报](https://data.eastmoney.com/report/industry.jshtml)页面，页面显示行业筛选和机构研报等导航/栏目，但没有提供 `report/list` JSON 字段表，也没有将 `emIndustryCode` 映射到明确行业代码体系或解释 `orgType="white"` 的枚举定义。页面分类与接口字段之间的关联因此仍未证实。

对公开网页资料的检索未找到可核对这两个键的官方契约。本结论表示现有可访问的官方页面材料不足，不证明东方财富内部没有定义。未对 Eastmoney 接口发起额外实时请求；近期同源连接失败及冷却保护继续有效，当前保留 raw 已足够完成低信息判断。

## 处置

- 两条完整字段身份均继续保持 `unverified`；不改主字典、registry、单位或跨源映射。当前空值/恒值不足以把字段从未知语义升级为任何等级。
- 项目已有低信息处理逻辑：全空字段归入 `all_missing_or_blank`，单一非空值归入 `constant_value`；恒定字段暂不参与普通数值碰撞，出现新值后再重新评估。无需修改碰撞代码。
- 保留原始字段身份和含义线索，不据此裁定 `emIndustryCode` 是哪套行业代码，也不裁定 `orgType` 是机构分类、展示样式或占位标记。
- 后续仅当合格采集出现 `emIndustryCode` 非空值或 `orgType` 新枚举时，才恢复对应字段的值域和官网核验；当前不重复请求 Eastmoney。

本轮未改变注册表计数：日常来源未验证路径 **451**，全部来源未验证路径 **571**。原始采集与既有碰撞报告均未改写。

## 验收

`.\scripts\run_offline_checks.ps1` 完整离线验收通过：语法 302 个文件、mypy 279 个源码文件、Black 285 个文件通过；数据访问、字典同步、Canonical contract、registry parity 均通过；离线测试 **1,746 passed、1 skipped、52 deselected、12 subtests passed**。该入口覆盖源码语法、类型、格式、同步闸门和离线测试。`pyproject.toml` 没有声明 Python 包构建后端，本轮只增补文档和审计证据，没有可运行的独立包构建目标。`git diff --check` 通过。
