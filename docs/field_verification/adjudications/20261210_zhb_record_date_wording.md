# ZHB 涨跌幅日期锚措辞修正（2026-12-10）

## 修正原因

2026-12-09 批次 03 的五条 ZHB 经验裁决将涨跌幅日期写作“来源数据日”。在 ZHB 数据结构中，这个短语可能被误读为压缩包日期或 `as_of_date`。实际复演以同一股票记录中的 `stat.date`（并要求 `full.date == stat.date`）作为记录行情日；`zhb_YYYYMMDD.zip`、`raw_zhb.json.zhb_date`、`meta.zhb_data_date` 和 `meta.sources.zhb.as_of_date` 仍表示独立的归档/来源数据日。

批次 03 完整审计表分别保留 `zhb_archive_data_date`、`zhb_record_date` 与 `official_trading_date`。该表 1,492 行合格观测中，归档日与记录行情日恰好相同；这说明本次样本没有出现两者不同的记录，不能据此把两个日期字段合并。`change_pct` 按记录行情日核对；`change_pct_1d`、`change_pct_2d` 分别按记录行情日之前第一个、第二个有效交易日核对。两项滞后字段共 988 行所指向的官方行情日不同于记录行情日，正是预期的 T-1/T-2 对齐。

## 修正后的含义

- `stat.change_pct`：记录行情日（`stat.date`）的涨跌幅。
- `stat.change_pct_1d`、`change_pct_1d`：记录行情日之前第一个有效交易日的涨跌幅；两个路径只在同一 ZHB 记录内核验为别名。
- `stat.change_pct_2d`、`change_pct_2d`：记录行情日之前第二个有效交易日的涨跌幅；两个路径只在同一 ZHB 记录内核验为别名。
- 当所指向的行情日是已核现金分红除息日时，涨跌幅以除息参考价为基准，而非上一交易日的实际收盘价。

## 证据与边界

本修正不增加样本、不改变五条路径与官方行情的匹配结果，也不改变单位、字段映射或来源日期策略；它只将语义的相对日期锚明确为记录行情日。完整样本及复演入口见[批次 03 ZHB 别名复验报告](../research/20261209_verified_revalidation/batch03_zhb_aliases.md)和[逐行审计表](../research/20261209_verified_revalidation/batch03_zhb_alias_official_audit.csv)。审计表 SHA-256：`9B3ED57DDA0DBB1525059745E59BB6A3F0AC7641068FA935B713CF5A0D53D530`；报告 SHA-256：`EA2B43E0DE4D3D3EE54BA5B4254EF14D55D9162C41D0F00A931AF00E9DAC0B28`。

本次没有发起网络采集。ZHB 归档日仍按归档包名、raw 与 meta 一致性校验；逐股记录日仍由 `stat.date` / `full.date` 表示。未修改 `temporal_policy.json`，也未将任何一轴推导为另一轴。
