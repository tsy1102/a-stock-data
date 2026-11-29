# 未知字段轮动第 50 轮：板块 Top10 投影字段血缘核验

## 今日采集状态与东财核查

`docs/field_verification/20261127/meta.json` 记录 2026-11-29 10:29:47 的一次性采集，运行自然日为 11-29，目标数据日为最近已完成交易日 11-27；本次仅补采 `push2ex.limit_down_pool`，状态正常、无异常。11-27 16:49 的完整归档中，东方财富 Push2 个股行情单元为 `ok`，20/20 只证券返回、错误和缺失均为 0。当前样本没有东财失败单元需要补采；本轮没有重复采集或另发东财请求，以免在休市日制造同一数据日的重复样本。

## 目标与样本

核验精确路径 `市场源(market_sources)::plate_rotation_top[].value` 是否为开盘啦上游独立字段。只使用 `MIN_CAPTURE_DATE=2026-10-15` 之后留存的 `raw_market_sources.json` 与 `meta.json`，不读取边界前样本。

26 个保留期目录中，23 个同时包含有效的矩阵和 10 行 Top10 输出。23 批的目录日与 `meta.data_date` 一致，市场源汇总状态均为 `ok`；其中 8 批有逐单元成功状态，15 批属于旧式粗粒度元数据，已明确标注为 `legacy_not_instrumented`，不把它们视为逐接口成功记录。

- 230/230 Top10 记录按排名与 `plate_rotation_matrix.plates[].cells[0]` 的 `code/name/value/color` 精确相同。
- 23/23 批的十行完整向量在矩阵日期轴中只有一个匹配列，均为 `dates[0]`；230/230 行的完整元组也只在该批矩阵的一列中出现。
- 矩阵每批有 20 个唯一日期，所有 cell 的日期均与对应日期轴位置一致。

逐批状态和 raw/meta 哈希见[批次审计表](20261129_r50_plate_rotation_top_value_batch_audit.csv)；230 条逐值比对见[样本表](20261129_r50_plate_rotation_top_value_samples.csv)。规范 SHA-256 分别为 `451e52908c6fa6d517e453ffe2d06ed41df2eae4ce9237468831c0d90be410b2` 和 `7aa775e674fd5aa63982331dde34281faebcbc4c13e589fcb707b328d954386c`。

## 代码与公开资料

当前 `collect_market_sources()` 只获取一次板块矩阵，再从每个排名行的首个日期单元构造 Top10 输出。历史 `get_plate_rotation_top()` 也通过矩阵适配器选取 `cells[0]`；旧版虽然另发一次请求，但产物仍是项目对矩阵单元的投影，且不能据此把两次请求视为同一响应批次。

短线侠[官方首页](https://duanxianxia.com/)和[通达信插件介绍](https://www.duanxianxia.com/web/tdx)提供“板块强度”“板块轮动”等语义线索，但没有发现 `/api/getPlateRotatData` 的正式字段表、公式或单位说明。因此不据此解释矩阵 `value`，也不推断其跨源等价关系或补写来源日期。

## 裁决与碰撞

- 将精确路径 `plate_rotation_top[].value` 标为 `disproved / project_derived_capture_output`，退出默认破解队列。这里否定的是它作为独立上游字段的身份，不表示采集值错误。
- 完整矩阵路径 `plate_rotation_matrix.plates[].cells[].value` 仍为未知；其业务含义、单位、算法和来源日期策略均未改变。矩阵 cell 日期仅适用于矩阵路径，不向 Top10 旧记录继承。
- 日常/全来源未验证路径数从 `488 / 608` 降至 `487 / 607`；全历史碰撞仍有 3 个主攻目标：`ulist239.f63`、`market_sources.raw_columns.col_11` 和矩阵 `value`。
- [R50 全历史碰撞报告](../20261129/r50_top_value_provenance/20261129_collision_report.md)覆盖 29 个有效交易日、1,400 个字段、1,855,204 条样本值。机器报告与候选审阅均为 `complete`；L1、L1-C、L4、新候选和护栏命中均为 0。86 条方法候选全部审阅，85 条证据不足、1 条拒绝；未获得可更新主字典的语义结论。

完整路径裁定、代码/测试哈希和历史调用边界见[结构化证据说明](../adjudications/20261129_market_sources_plate_rotation_top_value_provenance.md)。本轮不改采集接口、缓存、限流、来源日期策略或历史 raw/meta。
