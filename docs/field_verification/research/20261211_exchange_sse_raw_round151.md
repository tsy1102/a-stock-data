# 未知字段轮转第 151 轮：审查 `沪深交易所::sse_raw` 的路径身份

日期：2026-12-11。基线版本：17.9.21。只读取项目代码、注册表、保留期内采集归档和既有文档；未联网采集、未补采，也未读取 2026-10-15 前的样本。

## 结论

`沪深交易所::sse_raw` 是项目输出路径，不是上交所响应中的原始字段键。当前采集器从 `showTradePublicFile.do` 的 JSONP 响应读取 `fileContents` 列表，将其按 `\n` 拼接后写入 `sse_raw`。因此只将该精确身份改为 `disproved / project_derived_capture_output`，从默认未知字段队列退出；保留运行时输出和原始归档，不把它解释成上交所字段表中的独立业务字段。

保留期内仅有一个含 `raw_exchange.json` 的采集目录。该批次来源状态为成功、零错误、盘后，`as_of_date` 与响应 `trade_date` 均为 2026-12-04；其中 `sse_raw` 是空字符串。这个样本只支持路径与类型审计，不能证明非空文本的具体格式或内容语义。本轮的处置依据是当前代码生成链，而不是用空样本猜字段含义。

## 路径来源核验

1. `stock_common/sc_datasource/_eastmoney.py::_fetch_official_dragon_tiger` 请求上交所官方域名 `query.sse.com.cn` 的 `showTradePublicFile.do` 端点。解析 JSONP 后读取 `data.fileContents`，并在本地执行 `"\n".join(contents)` 写入返回对象的 `sse_raw`。项目初始化时也将其设置为空字符串；该路径没有从任何响应对象读取名为 `sse_raw` 的键。
2. `stock_common/sc_datasource/_eastmoney.py::dragon_tiger_backup` 原样转交这个本地输出；`scripts/capture_http_collectors.py::collect_exchange` 再将它写入 `raw_exchange.json`。因此注册表路径代表项目封装后的响应文本输出，不代表单个上游 schema 字段。
3. `docs/field_source_reference.md` §12.8.17 已将上交所 `fileContents` 标注为“沪市全文文本”并映射到 `sse_raw`。这支持输出用途，但不构成公开的键级接口规范。
4. `scripts/context_policy.py` 将 `exchange.records.sse_raw` 排除在默认碰撞路径之外；本轮不扩展其碰撞范围，也不影响深交所 `records` 及其他来源中任何同名字段。

## 保留期样本审计

完整清单及 SHA-256 见[逐批 CSV](20261211_exchange_sse_raw_manifest_round151.csv)。本轮只发现一个含 `raw_exchange.json` 的保留期目录；其 meta 来源状态成功且零错误，来源日期由 `meta.sources.exchange.as_of_date` 与 raw 的 `trade_date` 交叉核对，而非按目录日期推断。

| 项目 | 结果 |
|:--|--:|
| 保留期 `raw_exchange.json` 批次数 | 1 |
| 合格盘后批次 | 1/1 |
| raw / meta SHA-256 | 均已记录在 CSV |
| `raw_exchange.sse_raw` 路径 | 1/1 |
| 非空 `sse_raw` 值 | 0/1；唯一值为空字符串 |
| 上游 `fileContents` 原始响应归档 | 0；项目只保存拼接后的包装输出 |

## 裁决边界与队列变化

- `meaning` 只记录已由代码确定的生成关系，不声称非空 `fileContents` 的具体业务内容、字段拆分或格式契约已核实。
- 原始采集输出仍按原结构保留，`sse_raw` 仍可用于排障和来源审阅；此次 `disproved` 只否定它作为上游独立字段身份。
- 无别名、无 `mappings`、无跨提供方配对；没有改动来源日期、采集器、限流或其他字段状态。
- 日常未知字段数由 318 降至 317。这是排除一个项目输出路径，不代表新业务语义定案。
