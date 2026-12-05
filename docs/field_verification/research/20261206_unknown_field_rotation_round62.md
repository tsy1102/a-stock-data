# 未知字段轮动第 62 轮：ELTDX AuctionSeries 请求元数据

## 结论

将 `TDX-eltdx(适配层)::mode_or_selector_raw`、`start_raw`、`limit_or_count_raw` 通过固定版本来源契约核验，登记为 ELTDX v3.3.2 `AuctionSeries` 返回对象中的请求参数元数据。它们不是竞价业务数值；官方资料没有解释模式枚举、起始参数单位/范围、数量参数的具体限制边界，因此不作超出文档的推断。

裁决只确认该版本 ELTDX 客户端模型字段，不等同原生 TDX wire 字段定义，也不表示本项目每日采集已输出这些字段。未建立任何跨源映射或同源替代关系。

## 来源契约与字段

项目锁定 `eltdx==3.3.2`。ELTDX 固定版本的[7709 集合竞价过程快照文档](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/7709-%E9%9B%86%E5%90%88%E7%AB%9E%E4%BB%B7%E6%98%8E%E7%BB%86.md)将 `client.auctions.series(code, date=None)` 的返回模型标为 `AuctionSeries`，提供真实返回 JSON 和字段表。项目主字段参考 §12.13.10F 已将这些顶层键列在集合竞价字段表。

| 完整来源身份 | 官方模型定义 | 样例值 | 未确认范围 |
|:--|:--|--:|:--|
| `TDX-eltdx(适配层)::mode_or_selector_raw` | 模式/选择器原始参数 | `3` | 选择器值域及每个值的业务含义 |
| `TDX-eltdx(适配层)::start_raw` | 起始参数原始值 | `0` | 单位、范围及是否表示记录偏移 |
| `TDX-eltdx(适配层)::limit_or_count_raw` | 数量参数原始值 | `500` | 单位及其表示请求上限还是实际返回数量 |

上述样例来自官方文档的 `AuctionSeries` JSON；官方字段说明分别为“模式 / 选择器原始值”“起始参数原始值”“数量参数原始值”。样例值不作为完整枚举或参数约束。

机器裁决见[来源契约决定](../adjudications/20261206_eltdx_auction_request_metadata_source_contract.json)。三个字段均使用 `verify_source_contract`；裁决工具预览与应用结果均为 `source_contract_verified: 3`、`mappings_added: 0`。

## 采集覆盖与边界

按 `scripts/capture_retention.py::MIN_CAPTURE_DATE`（2026-10-15）检查保留期内 31 份 `raw_eltdx.json`，递归搜索上述三个键，命中为 0。此前对同一保留期所有 31 批的结构审计未发现 `AuctionSeries` 对象；当前 `scripts/capture_tcp_collectors.py::collect_eltdx` 不调用 `client.auctions.series()`。因此没有把官方样例误写成项目采集样本，也没有为了确认包装器字段而扩大每日采集。

全保留期探索碰撞覆盖 34 个有效交易日、1,356 个观测路径和 2,183,656 条样本值，没有新建可审定数值候选；见[机器报告](../collision_research_20261206/exploratory/20261206/full_retained_sweep_20261206/20261206_collision_report.md)。既有 `ulist239::f63` 因多轮同源锚对撞无新候选仍按历史记录继续搁置；本轮没有用跨提供方数值相等制造候选。

本轮只改字段身份和文档，不改网络采集器、限速或冷却策略。主字典日常未验证字段由 411 降至 408，状态冲突仍为 4。

## 继续待核

- `TDX-eltdx(适配层)::reserved_zero`：该裸叶名出现在不同返回模型语境中，未能从旧注册身份唯一判定完整模型路径，暂不裁决。
- `TDX-eltdx(适配层)::unknown_tail_raw`：上游把它保留为成交记录尾部原始字段，但没有解码其内容含义；仍属有待研究的原始负载。
- 其他未验证字段仍须按完整来源路径逐项轮动；不能因本轮官方模型文档存在，就推断每日采集覆盖或其他来源等价。
