# ELTDX 分类行情比例编码字段裁决（2026-11-26）

## 结论

本轮核实并定案 `TDX-eltdx(适配层)` 的三个精确来源字段：

| 字段 | 已确认含义 | 已确认范围 | 尚未确认 |
|---|---|---|---|
| `opening_rush_raw` | 开盘抢筹解析值的原始整数编码；`raw / 100 = opening_rush` | 解析值单位为 `%`，原始步长为 `0.01%` | 指标算法、正负方向的业务解释 |
| `short_turnover_raw` | 短周期换手解析值的原始整数编码；`raw / 100 = short_turnover` | 原始字段和同记录解析值的比例 | 短周期定义、计算窗口、分母、解析值单位 |
| `rise_speed_raw` | 涨速解析值的原始整数编码；`raw / 100 = rise_speed` | 原始字段和同记录解析值的比例 | 涨速计算窗口、解析值单位 |

这些裁决只确认固定 ELTDX v3.3.2 适配层输出路径，不把 ELTDX 文档称作通达信官方协议，不解释未公开的指标公式，也不创建跨源映射。

## 证据

- 项目固定 `eltdx==3.3.2`。上游 7709 分类行情字段表逐项将 `rise_speed_raw/rise_speed`、`short_turnover_raw/short_turnover`、`opening_rush_raw/opening_rush` 作为同一指标的原始值与解析值配对；字段手册将 `opening_rush` 描述为开盘抢筹值、单位 `%`。
- 项目 `scripts/capture_tcp_collectors.py::collect_eltdx` 调用 `client.helpers.realtime_rank()`；返回行的 `raw` 保留 `CategoryQuoteRecord`，并由 `_jfy` 序列化至 `raw_eltdx.global_helpers.realtime_rank.rows[*].raw`。因此字段路径可精确追溯。
- 按 [`capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15`，审计保留期内 24 个有 ELTDX 榜单的归档批次，每批 80 行。三个字段各有 1,920 个原始值/解析值配对；逐行 `raw / 100` 均与同一记录的解析值精确相等，均为 0 反例。
- 完整逐行值和每批 raw/meta 文件 SHA-256 见[审计 CSV](../research/20261126_eltdx_scaled_raw_fields_audit.csv)，规范 LF SHA-256：`96c7a460777221e3c5f4d9de2541bf46b071f76294040fbea255bb2c71eee1c6`。文件夹日期在此只用于定位留存证据，不被当作来源行情日或业务日期。

## 边界

`opening_rush` 的公开单位允许将原始整数步长表述为 `0.01%`；另外两项没有足以确定解析单位的定义，因此只记录“协议原始整数编码”，不推断百分比。高相关、同日数据或相同字段名均未用于建立任何跨来源关系。

机器裁决见 [`20261126_eltdx_scaled_raw_fields.json`](20261126_eltdx_scaled_raw_fields.json)。

## 上游参考

- [ELTDX v3.3.2 7709 分类行情字段与路径](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/7709-%E5%88%86%E7%B1%BB%E8%A1%8C%E6%83%85.md)
- [ELTDX v3.3.2 字段手册](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/FIELD_REFERENCE.md)
