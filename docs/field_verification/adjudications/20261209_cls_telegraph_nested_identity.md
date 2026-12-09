# 第 128 轮：核对财联社电报的专题和关联证券字段

2026-12-09。仅定案 `财联社(cls)` 的四个实际电报输出路径；不涉及盘中行情字段、其他数据接口，或与其他提供方的映射。

- 将第 124 轮中没有合格观测的字段与对应运行来源的实际 JSON 结构逐份核对，读取 411 份状态 ok/partial 的档案，242 个身份有登记运行别名，29 个出现同名叶。此为[结构筛查](../research/20261209_round128_scoped_retained_leaf_sweep.csv)，同名不等于精确路径或合格数据日。
- [32 份成功财联社归档的精确路径表](../research/20261209_round128_cls_telegraph_exact.csv)经递归检查未发现根级裸 `id/name/code` 作为这些字段的承载。电报的专题 `id/name` 分别有 2,223 个非空值，电报的关联证券 `code/name` 分别有 260 个非空值。档案目录只用于定位，稿件的发布日期/时间来自电报记录和公开页。
- [采集入口](../../../scripts/capture_http_collectors.py#L1110)写出 `telegraph`；[转换入口](../../../stock_common/sc_datasource/_eastmoney.py#L1294)分别处理两组上游数组：`subjects[].subject_id/subject_name` 与 `stock_list[].StockID/name`（后者具有同对象上的 `stock_code/stock_name` 回退）。未改动代码。
- 专题的正向对照采用财联社自家公开专题页：[1321 人工智能](https://api3.cls.cn/share/subject/1321?os=android&sv=875)、[1555 A股公告速递](https://api3.cls.cn/share/subject/1555?os=android&sv=875)、[1098 美股动态](https://api3.cls.cn/share/subject/1098?os=android&sv=875)。同一个成功归档 2026-12-04 中三个编号分别与这三个专题名完全一致。编号不是新闻稿本身的 ID；[中国西电稿件](https://api3.cls.cn/share/article/2553263?app=&os=android&sv=876)的稿件号是 2553263，记录关联专题为 1555。
- 关联证券的对照：[财联社中国西电稿件](https://api3.cls.cn/share/article/2553263?app=&os=android&sv=876)与[上交所证券档案](https://www.sse.com.cn/assortment/stock/list/info/company/index.shtml?COMPANY_CODE=601179)支持电报记录中的 `sh601179` / 中国西电；[长春高新稿件](https://api3.cls.cn/share/article/2552156?app=&os=CailianpressWeb&sv=878)与[深交所披露](https://disc.static.szse.cn/download/disc/disk03/finalpage/2026-10-24/682cc75c-7f05-46b3-92b6-aa3d1b46e963.PDF#page=1)支持 `sz000661` / 长春高新；[中原环保稿件](https://api3.cls.cn/share/article/2551128?app=&os=web&sv=860)与[深交所披露](https://disc.static.szse.cn/disc/disk03/finalpage/2026-04-03/09cd9e89-605d-4bc8-bd81-d42b3debc868.PDF#page=1)支持 `sz000544` / 中原环保。代码保留提供方市场标记；不声称所有股票市场格式统一，名称是稿件关联股票显示名，不当作发行人全称。
- 退役历史裸 `id`、`code`、`name`；其原状态和引用均保留。裸 `name` 不指定唯一承接路径。四条完整路径分别登记，避免将专题名和关联证券名混为一个字段。仅确认输出角色，不判断专题分类算法、证券关联算法、股价或收益。
- 非目标项：`沪深交易所::sse_raw` 的唯一留存记录为零长度字符串，当前代码会拼接沪市上游 `fileContents`；缺上游原文，不能按同一原始记录复算，不改状态。可确认来源日期且采集成功的 KPH 历史 `open_time` 比较中，1,393 条均为 0；留在低信息队列。
