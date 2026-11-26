# ELTDX 统一层开盘抢筹字段核验（2026-11-26）

## 裁决范围

目标是精确字段 `TDX-eltdx(适配层)::eltdx_opening_rush`。本次确认统一层投影的字段身份、业务标签和单位，不判断其正负值对应的交易行为，也不建立跨来源映射。

## 证据

1. **通达信官方定义**：通达信公式函数列表将 `DYNAINFO(104)` 定义为“开盘抢筹幅度”，适用于沪深京报价界面行情数据。该定义确认字段角色，但没有公开计算公式或正负值业务方向。[官方函数列表](https://help.tdx.com.cn/gspt/docs/markdown/redword/functionlist.html)
2. **固定版 ELTDX 字段契约**：项目固定 `eltdx==3.3.2`。该版本将 `0x054b CategoryQuoteRecord.opening_rush` 定义为原生分类行情提供的开盘抢筹值，单位为 `%`；`opening_rush_raw` 是其原始整数编码。协议解析器以 `opening_rush_raw / 100` 得到解析值。[ELTDX 字段手册](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/FIELD_REFERENCE.md)；[0x054b 解析实现](https://github.com/electkismet/eltdx/blob/v3.3.2/crates/eltdx-protocol/src/commands/quotes.rs)
3. **项目运行路径**：`core/data_provider.py` 从 `_eltdx.get("opening_rush")` 直接赋值给 `eltdx_opening_rush`；`stock_common/sc_schema.py` 将统一字段声明为 `float`。该映射没有再换算或改变字段值。
4. **保留样本复核**：2026-10-15 起 24 个有效归档批次、每批 80 行，共 1,920 组 `opening_rush_raw` / `opening_rush` 值。1,920/1,920 行满足 `raw / 100 == opening_rush`，没有反例。逐行值及对应 raw/meta 文件摘要见 [`20261126_eltdx_scaled_raw_fields_audit.csv`](../research/20261126_eltdx_scaled_raw_fields_audit.csv)，规范 LF SHA-256：`96c7a460777221e3c5f4d9de2541bf46b071f76294040fbea255bb2c71eee1c6`。这项复核支持字段解码和百分比刻度，不证明算法或正负方向。
5. **来源字段已有裁决**：精确来源字段 `TDX-eltdx(适配层)::opening_rush` 已在 [2026-11-10 ELTDX 来源契约裁决](20261110_eltdx_volume_rush_locked_fields.md) 中确认名称和 `%` 单位，并明确保留算法、方向未知。

## 结论与边界

`eltdx_opening_rush` 定义为“通达信实时行情中的开盘抢筹幅度”，单位 `%`，其值是来源字段 `opening_rush` 的直接投影。该字段达到来源内语义定案条件，可退出未知字段队列。通达信官方说明和现有样本都没有公开计算方法或正负值对应的业务方向；因此不把正值解释为“主力抢筹”，也不据此给策略信号背书。历史归档 `field_source_reference.md` 中旧的正值解释不是真源，当前释义以 registry 和生成的字典视图为准。
