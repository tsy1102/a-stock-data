# 未知字段轮动第 61 轮：ELTDX `TradeTick.price_acc_raw` 与 `AuctionSeries.points` 契约核验

## 目标与边界

优先核查通达信适配源中两个仍未验证、且锁定版 ELTDX 文档有精确模型定义的字段。结论限定为 `requirements.txt` 固定的 `eltdx==3.3.2` 客户端模型；不据此声称它们是原生 TDX wire 字段、已进入本项目日常 raw，或与其他来源字段相同。

## 官方契约核查

| 注册身份 | v3.3.2 官方定义 | 核验边界 |
|:--|:--|:--|
| `TDX-eltdx(适配层)::price_acc_raw` | `TradeTick` 单条成交记录的价格原始编码。对沪市 `110/113/118`、深市 `123/127/128` 可转债，按千分之一元编码：`price=price_acc_raw/1000`，`price_milli=price_acc_raw`。 | 仅适用于手册列明的可转债代码；未外推其他品种，也未把名称解释成跨成交累加值。 |
| `TDX-eltdx(适配层)::points` | `AuctionSeries` 的竞价过程点列表，元素为 `AuctionPoint`。 | 方法文档明确：列表按服务端响应顺序保留；即便有 `09:25` 时点，也只是过程快照，不是正式开盘撮合。 |

证据来自锁定版[字段手册 §可转债分笔数量与价格](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/FIELD_REFERENCE.md)及 [AuctionSeries/AuctionPoint 字段表](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/FIELD_REFERENCE.md)，以及[方法手册 §集合竞价](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/METHOD_REFERENCE.md)。项目参考表把 `price_acc_raw` 标作“累计价差原始值”，该旧标签可能误读为跨成交累计。本轮按官方契约修正为“成交价格原始编码”，并保留品种范围。

## 保留期采集核查

保留起点为 `scripts/capture_retention.py::MIN_CAPTURE_DATE`（2026-10-15）。对起点至 2026-12-04 的 31 份直接日期目录 `raw_eltdx.json` 与配套 `meta.json` 做结构/来源元数据审计：

- 29 批满足目录日与 `meta.data_date` 一致、来源状态 `ok`、20/20 接收、`n_error=0`；
- 2026-10-19 状态为 `ok`，但逐源接收计数缺失，不计入严格合格批次；
- 2026-12-01 来源状态为 `failed`，不计入严格合格批次；
- 对全部 31 份 raw 搜索 `TradeTick`、`AuctionSeries`、`AuctionPoint`、`price_acc_raw`、`unknown_tail_raw`、`reserved_zero`、`points`、`trade_ticks` 与 `auction_snapshots`，未发现目标路径标记。

`scripts/capture_tcp_collectors.py::collect_eltdx` 当前不调用 `client.trades.*` 或 `client.auctions.series()`。因此保留历史 raw 没有这些模型的项目样本值；本轮没有为填充这两个接口而扩大日常采集。逐批目录日、来源采集时间、状态、计数及 raw/meta SHA-256 见[审计清单](20261204_r61_eltdx_model_capture_manifest.csv)。

## 裁决与待办

用 `verify_source_contract` 将 `price_acc_raw` 与 `points` 两条既有未验证身份升级为 `verified_by_source_contract`。字段注册表、字典及聚合视图由裁决管线生成；未创建跨源 `mappings`，未改变采集器或来源优先级。官方契约足以确认上述客户端模型字段，不足以说明本项目采集输出、原始线协议编码的所有品种口径或跨源对应关系。

ELTDX 另有未验证路径仍待逐项核验。本轮不凭名称或邻接字段推定 `reserved_zero`、`unknown_tail_raw`、`mode_or_selector_raw`、`start_raw`、`limit_or_count_raw` 等字段；它们继续留在未知队列，等待精确契约或合格样本证据。

本轮将主字典未知字段从 437 条降至 435 条，状态冲突仍为 4 条。

## 验收

- `scripts/registry_parity.py --accepted-debt-manifest ...`：原生 token parity、字段投影、聚合语义、来源契约裁决和字段矩阵均通过；`scripts/gen_field_dict.py --check` 通过。
- `scripts/run_offline_checks.ps1`：语法 322 个文件、Mypy 297 个源码文件、Black 303 个文件均通过；AxData 新鲜度、数据访问收口、字典/附录同步、Canonical contract 与 registry parity 均通过。
- 离线测试：1,837 passed、1 skipped、52 deselected、12 subtests passed，用时 523.64 秒。`git diff --check` 在提交前复核。
- `pyproject.toml` 未声明 Python 包构建后端，本项目没有独立的 wheel/build 目标；以上入口覆盖仓库定义的完整离线验收。
