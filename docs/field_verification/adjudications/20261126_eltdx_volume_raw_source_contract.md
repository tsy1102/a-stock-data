# ELTDX `volume_raw` 来源内定案

## 结论

确认 `TDX-eltdx(适配层)::volume_raw` 是项目当前 ELTDX 日 K 采集路径中的成交量 compact-float 协议原始编码值。它与 SDK 解码后的 `volume_wire_value` 以及按证券品种换算的 `volume_lots` 分别存储。

这次定案确认字段角色，不确认 compact-float 的位级编码/解码算法；`volume_raw` 不是可直接按股或手解释的数量，也不建立跨来源映射。

## 契约与项目路径

- `requirements.txt` 固定 `eltdx==3.3.2`；核验版本 tag commit 为 `646c7a5d53cae3c243a1d6b705188fe9880a3e03`。
- 上游固定版 [`7709-K线周期线.md`](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/7709-K%E7%BA%BF%E5%91%A8%E6%9C%9F%E7%BA%BF.md) 在 KlineBar 字段表中将 `volume_raw` 定义为成交量 compact-float 原始值，并与 `volume_wire_value` 解码值、`volume_lots` 手数区分。文档另列普通 A 股和可转债的手数换算差异，不能把原始编码整数直接套用统一换算。
- `scripts/capture_tcp_collectors.py::collect_eltdx` 调用 `client.bars.get(..., period="day", count=5, include_raw=True)`，并把 `KlineSeries.bars` 序列化到 `stocks[*].kline_day[*]`。

## 保留样本核验

审计只读取 `scripts/capture_retention.py::MIN_CAPTURE_DATE`（2026-10-15）及之后的 `raw_eltdx.json`。每条记录的 K 线数据日使用自身 `KlineBar.time`；采集目录日期只用于识别归档批次，不用来给历史 K 线标注日期。

| 覆盖项 | 结果 |
| --- | ---: |
| 采集批次 | 24 |
| 证券数 | 20 |
| KlineBar 观测 | 2,400 |
| 不同证券 / K 线时间键 | 680 |
| 不同 K 线日期 | 36 |
| 三个成交量字段缺失 | 0 行 |
| 重复键中 `volume_raw` / `volume_wire_value` / `volume_lots` 取值变化 | 0 组 |
| 重复键中 `record_hex` 有变化 | 459 组 |

因此 2,400 是观测行数，不是 2,400 个独立证券/日期样本。重复键的成交量字段值稳定，但其他原始记录字节可能变化；本审计只用于字段路径、字段共现和来源契约核验，不从这些重复观测推导编码公式。

逐行值、来源 K 线时间、重复键统计及各自 `raw_eltdx.json` SHA-256 见 [`20261126_eltdx_volume_raw_audit.csv`](../research/20261126_eltdx_volume_raw_audit.csv)，证据文件 SHA-256：`1594a9f33c990b9eb9a39ff5f4daff42472d47faadbab81088f3bb21df4b237d`。
