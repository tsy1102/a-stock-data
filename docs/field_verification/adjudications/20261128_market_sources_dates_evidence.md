# `market_sources::dates` 来源内语义核验

## 定案范围

精确注册身份为 `市场源(market_sources)::dates`。本裁决将其规范名改为 `plate_rotation_matrix_date_axis`，定义为短线侠板块轮动矩阵每列显示的日期标签序列，格式为 `YYYY-MM-DD`，按最新至较早排列。`plates[*].cells[i]` 对应 `dates[i]`。

这些日期只描述该板块轮动矩阵各列所标注的日期；它们不是运行自然日，也不自动等于采集目录 `data_date`，更不为同一 `market_sources` 文件内的其他接口提供来源日期。结论只覆盖 `source=kaipan` 的板块轮动矩阵适配输出，不推广到同名字段或其他来源。

## 精确路径与解析依据

[`scripts/capture_catalog.py`](../../../scripts/capture_catalog.py) 将 `market_sources.plate_rotation_matrix` 登记为 `stock_common.get_plate_rotation_matrix(source=kaipan)` 的输出。适配器 [`stock_common/sc_plate_rot.py`](../../../stock_common/sc_plate_rot.py) 向 `https://v.duanxianxia.com/api/getPlateRotatData` 发送 `from=kaipan` 请求；`_parse_dates()` 从返回 HTML 的表头正则提取 `YYYY-MM-DD`，代码注释明确为 newest-to-oldest。`get_plate_rotation_matrix()` 把该列表作为返回对象的 `dates`，并按同一索引 `di` 将 `dates[di]` 写入每个 `cells` 项的 `date`。

保留起点后的 26 份 `raw_market_sources.json` 均只出现一条复数键 `dates` 路径：`plate_rotation_matrix.dates`。本地适配器代码自 2026-08-14 起已明确该输出契约，至本轮样本期间未改变该日期解析与索引映射逻辑。短线侠官方功能页将“板块轮动”列为产品功能，但未公开该 API 的字段 schema；因此本结论解释的是项目采集器从该页面矩阵提取的日期标签，不声称存在官方 API 字段说明。[官方功能页](https://www.duanxianxia.com/web/tdx)

## 全部保留样本审计

审计覆盖 `MIN_CAPTURE_DATE=2026-10-15` 之后到 2026-11-27 的 26 份采集目录。23 份 `market_sources` 为 `ok` 且包含完整矩阵：每份恰有 20 个有效、唯一、降序日期标签，10 个板块行、共 200 个单元；逐批 200/200 个单元均按索引对应日期标签。合计审计 23 个完整响应、460 个日期标签及 4,600 个矩阵单元—日期对应关系，未发现反例。

2026-10-15、2026-10-16 与 2026-10-26 的矩阵缺少有效日期/板块行，全部排除，不计作反例。逐批 `raw_market_sources.json`、`meta.json` 哈希以及日期数组、覆盖和排除原因记录于[完整审计表](../research/20261128_market_sources_dates_axis_audit.csv)，CSV SHA-256：`667ab9a7a381881ad9f11c31a152222c1ffeceaeec9c50128bfc3af15346ef1e`。解析代码 SHA-256：`e186672db7ac14d78327c3859c90f2a3a3bf66e831de48d9bd921ba12934d879`。

有两份完整响应的首个矩阵日期早于目录目标日：目录 `20261117` 的首日期为 `2026-11-16`，目录 `20261119` 的首日期为 `2026-11-18`。未推断该差异成因，也没有用目录日期替换来源表头日期。这些样本支持本字段表示矩阵实际标注的日期序列，并说明不能仅凭采集目录推导矩阵最新列日期。

## 结论边界

将字段释义定案为“板块轮动矩阵列头日期序列”及其新到旧顺序；不据此认定该接口一定在采集日更新，不推断首日期与目录目标日不一致的原因，不把首日期推广到混合 `market_sources` 其他子接口，不创建跨源映射。若适配器改为其他 `source`、上游矩阵结构或日期解析规则变化，应重新核对该字段。
