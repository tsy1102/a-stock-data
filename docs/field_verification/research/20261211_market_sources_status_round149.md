# 未知字段轮转第 149 轮：校正 `market_sources::status` 路径身份

日期：2026-12-11。基线版本：17.9.19。仅检查保留期内本地采集归档和公开文档；没有运行采集或补采。

## 结论

旧登记 `市场源(market_sources)::status` 是未限定的历史身份，不能代表一个精确运行字段。保留期内的 `raw_market_sources.json` 没有独立根路径 `status`；同名键实际出现在两个不同上下文：上游响应路径 `cls_market_emotion.up_down_dis.status`，以及采集器写入的 `__source_meta__.levistock_daily_candidate.status`。后者是项目候选探测元数据，不是市场源响应字段。

本轮将旧裸身份退役为 `disproved / retired_legacy_path`，并将实际响应路径 `市场源(market_sources)::cls_market_emotion.up_down_dis.status` 以 `unverified / runtime_path_unregistered` 登记。**没有确认其业务语义，也没有把 `true` 解释成接口成功、数据有效或交易状态。** 该精确字段在合格采集批次中始终为布尔 `true`，按恒值低信息规则暂缓重复破解，等待值变化或上游对精确路径给出定义。

## 项目规则与身份复核

- 本轮遵循完整 `(source, code path)` 身份、保留边界 `2026-10-15`、非字段元数据隔离和恒值字段暂缓规则；不以运行自然日或目录名推断来源实际数据日。
- [`capture_catalog.py`](../../../scripts/capture_catalog.py#L77) 将该采集单元标为 `market_sources.cls_market_emotion`，接口为 `levistock.market_emotion_cls`，提供方提示是 CLS，但 `identity_status` 仍是 `unconfirmed`。因此本轮只在项目运行源 `市场源(market_sources)` 下登记路径，不把接口提示提升为已确认的提供方归属。
- [`get_cls_market_emotion`](../../../stock_common/sc_datasource/_misc.py#L218) 调用 `levistock.market_emotion_cls()` 并原样返回非空字典；原始树中的完整键路径由适配器响应带入，没有本地改名或新增业务字段的步骤。
- 项目探测器状态由 [`levistock_daily_probe.py`](../../../scripts/levistock_daily_probe.py#L297) 生成，采集器再将其放在 `__source_meta__.levistock_daily_candidate` 下；其同名键不应并入业务响应字段。
- 公开的 [Levistock 接口说明](https://github.com/fleetinglife/levistock/blob/main/README.md)只把父对象 `up_down_dis` 描述为“涨跌分布(dict)”，没有说明子键 `status` 的含义。它是客户端仓库说明，不是 CLS 的字段契约。

## 保留样本路径审计

从 `2026-10-15` 起，找到 32 个含 `raw_market_sources.json` 的采集目录。32 个目录的 `meta.data_date` 均与目录日期一致，raw SHA-256 均不同。完整树扫描得到：

| 检查项 | 结果 |
|:--|--:|
| `$.cls_market_emotion.up_down_dis.status` 精确响应键 | 32/32，值均为布尔 `true` |
| `$.__source_meta__.levistock_daily_candidate.status` 项目元数据键 | 32/32 |
| 可用于恒值审查的合格采集批次 | 30；其中 29 批为聚合来源 `status=ok`、`n_error=0` 且无 raw 错误标记，另 1 批为 CLS 子接口单元 `status=ok`、`error_count=0`、`collector_invoked=true` |
| 合格批次中目标字段值 | 30/30 为布尔 `true` |
| 元数据日期与目录不一致 | 0 |

排除两批：2026-10-19 缺少 `n_error` 且没有子接口级质量记录；2026-10-26 聚合来源为 `partial`，错误标记属于 `kpl_sentiment`，且该旧批次没有 CLS 子接口级状态记录。2026-12-02 虽有 `kpl_plate_strength` 错误，但 CLS 子接口自己的记录为成功且零错误，所以只针对这个精确 CLS 路径纳入恒值审查。

这里的日期只用于核对归档完整性和采集批次资格。CLS 子接口的来源实际数据日未获确认；本轮不把 30 个采集批次称作 30 个独立来源数据日，也不据此判断涨跌分布对应的交易日。

逐批状态、完整路径、错误路径、raw/meta SHA-256 见[审计清单](20261211_market_sources_status_manifest_round149.csv)；计数、合格标准与路径命中摘要见[结构审计 JSON](20261211_market_sources_status_audit_round149.json)。

## 裁决边界与队列

- 旧 `市场源(market_sources)::status` 不指定单一 canonical：裸身份同时混淆了业务响应字段和项目元数据。保留原状态快照、参考证据和聚合快照；不创建别名或跨源映射。
- 新完整路径留在未知字段队列，释义、规范名和单位为空；在官方/可追溯上游定义出现前，`true` 的意义仍未定。
- 新路径暂缓条件只针对该完整身份。若合格 CLS 子接口响应中出现不同值，或其实际提供方发布精确字段定义，则重新开放审查。
- 本轮无字段语义定案、无采集器或日期规则更改。生成视图后，日常未知字段数应保持 **319**：旧歧义身份退出队列，新完整未知路径补入队列。
