# `market_sources.plate_rotation_matrix.plates[].cells[].date` 裁决证据

复核日期：2026-12-04。精确运行身份：`市场源(market_sources)::plate_rotation_matrix.plates[].cells[].date`。

## 裁决范围

定案为“板块轮动矩阵单元对应列的日期标签”，格式 `YYYY-MM-DD`。该路径是适配器把矩阵日期轴中的同索引值复制到 cell 后生成的输出字段，不是另一个独立上游字段。它不表示采集运行日、目录目标数据日或 `market_sources` 整体的来源实际数据日；不据此确认提供方身份，也不创建跨源映射。

## 路径与依据

- 短线侠官方功能页列有“板块轮动”，但未公开 `getPlateRotatData` 的字段 schema。公开页：[通达信插件与功能介绍](https://www.duanxianxia.com/web/tdx)。
- 项目采集目录把 `market_sources.plate_rotation_matrix` 路由到 `stock_common.get_plate_rotation_matrix(source=kaipan)`。适配器从接口返回的 HTML 表头提取日期轴 `dates`，再按同一索引生成 `cells[i].date = dates[i]`。因此本裁决确认的是项目运行输出路径及其映射，不声称官网将 `cells[].date` 定义为独立原始响应键。
- 上级日期轴 [`市场源(market_sources)::dates` 日期轴裁决](20261128_market_sources_dates_evidence.md)已于 2026-11-28 定案为矩阵列头日期标签，且明确不等同目录日或通用 `as_of_date`；本字段只是该轴在每个单元上的重复表达。

## 保留样本

按 `MIN_CAPTURE_DATE=2026-10-15` 审核保留期内矩阵。已有日期轴审计覆盖 23 个完整成功批次（2026-10-19 至 2026-11-27），4,600 个 cell—日期轴配对均吻合。此次增量复核 2026-11-30、12-01、12-02、12-03 四批：矩阵子接口均为 `ok`，每批 200 个单元，新增 800/800 配对吻合、零反例。2026-12-02 与 12-03 的 `market_sources` 总状态为 `partial`，但对应 `market_sources.plate_rotation_matrix` 子接口状态为 `ok`、`error_count=0`；仅按子接口状态纳入。

合计 27 个完整矩阵批次、5,400 个 cell—日期轴配对，精确相同 5,400，差异 0。早期未单独记录子接口状态的 15 批标注为 `not_instrumented`，仅限其 `market_sources` 总状态为 `ok` 的结构性样本。两批最新矩阵日期早于目录目标日：2026-11-17 目录的最新矩阵标签为 11-16，2026-11-19 目录为 11-18。因此矩阵日期标签不能替代目录日，也不能仅凭其最新标签推广为来源通用数据日。

- 原有逐批日期轴审计（含历史批次及排除理由）：[`20261128_market_sources_dates_axis_audit.csv`](../research/20261128_market_sources_dates_axis_audit.csv)，SHA-256 `667ab9a7a381881ad9f11c31a152222c1ffeceaeec9c50128bfc3af15346ef1e`。
- 四批增量审计：[`逐批清单`](../research/20261203_market_sources_plate_cell_date_increment_batches.csv)，SHA-256 `2b595540a014e0399dd4277c3aa494f8c68584e49c586e1b689d39d6612a02c2`；[`逐单元配对`](../research/20261203_market_sources_plate_cell_date_increment_samples.csv)，SHA-256 `97bc705d52b7c0d3670fd95d6ff4a72ec9217e82aa5b5d6217d30f387e6b8e85`。
- 适配器 `stock_common/sc_plate_rot.py` SHA-256：`d0bf5ab72f437fe342e4404ae3a0d30d1b78f436f771a8b80ae5a1751ad2078a`；采集路由 `scripts/capture_catalog.py` SHA-256：`3ad6b79035c4e393cc6aacdc1f6acc4f4a295b7ee112e17009deb08c9f1ea6a3`。

## 边界

采集元数据仍将该矩阵提供方身份标为 `unconfirmed`；本裁决不把 `source=kaipan` 等同于开盘啦 KPL 或开盘红 KPH。官方页面没有正式 API 字段表，故不推断标签所对应交易所的行情时点、计算刷新规则或字段在其他接口中的日期含义。未来接口、HTML 结构或适配器映射改变时，应重新核验。
