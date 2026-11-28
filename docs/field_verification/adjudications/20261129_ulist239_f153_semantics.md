# 东方财富 Ulist239 `f153` 来源内释义

## 裁决

`东财-ulist239(np/get)::f153` 表示**最新已发布报告期的季度序号**，例如 `3` 表示该报告期为第三季度。该字段不含年份、报告期末日期或公告披露日期，单位为“季度序号”。本结论仅确认 Ulist239 的来源内语义，不建立跨来源 `mappings`，也不把该字段当作行情观测日期。

## 精确采集路径

[`scripts/capture_http_collectors.py`](../../../scripts/capture_http_collectors.py) 的 `collect_ulist239()` 请求东方财富 `https://push2delay.eastmoney.com/api/qt/ulist.np/get`，将响应 `diff` 行原样保存在 `stocks[证券代码].data`；`f153` 因此对应该响应行的原始键 `f153`，没有中间重命名或计算。相同函数和留存样本以 Ulist `f297` 为逐股日期见证。

## 留存样本

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的保留边界，仅使用 2026-10-15 之后的原始样本。逐条比较 Ulist `f153` 与已验证的同属东方财富提供方路径 `东财-push2(stock/get)::f62`：

- 纳入 7 个来源日期：2026-11-05、11-06、11-09、11-10、11-17、11-18、11-27；每个日期 20 只股票，共 **140 组**。
- 每组都要求 Ulist `f297` 等于目录数据日，且 Push2 `f86` epoch 按 `Asia/Shanghai` 转换后也等于同一数据日。140/140 两个日期见证均通过。
- `f153` 与 `f62` **140/140 逐值相等**，无缺失、无反例；两列全部观测值均为 `3`。
- 2026-11-04 的 20 条 Ulist 记录没有 `f297`，元数据也没有 Ulist 来源日期，故即使 Push2 `f86` 能对上目录日，也不纳入 Ulist 日期合格样本。
- 逐股票、逐日期原始值及三份批次文件哈希见[交叉路径样本 CSV](../research/20261129_eastmoney_ulist239_verified_path_crosswalk_samples.csv)；八个批次（含被排除的 11-04）的采集日期、阶段和 raw/meta 哈希见[批次哈希清单](../research/20261129_eastmoney_crosswalk_batch_hashes.csv)。

Push2 `f62` 的当前逐源注册状态为 `verified`，现有释义为“最新已发布报告期的季度序号（如 2=中报、3=三季报；不含年份）”；该字段的历史与官方报告期核验摘要见[2026-11-07 历史再破解记录](20261107_historical_large_recrack_second_pass.md)。本轮 Ulist 完整可比样本与该已验证路径逐值相同，故将其语义用于定义 Ulist `f153`，而不把两条路径合并或替代其中任一采集。

外部核对：贵州茅台（600519）的[上交所公告目录](https://www.sse.com.cn/assortment/stock/list/info/announcement/index.shtml?productId=600519)列有 2026 年第三季度报告；[巨潮资讯官方报告 PDF](https://static.cninfo.com.cn/finalpage/2026-10-31/1225649896.PDF)标题明确为《贵州茅台酒股份有限公司 2026 年第三季度报告》。该公告用于确认样本中的 `3` 与第三季度报告标签相符，不据这一家公司外推其他字段或年份。140 组 Ulist/Push2 逐值结果才是来源路径继承依据。

## 相邻候选与边界

同一批 140 组还显示 Ulist `f107` 与 Push2 `f118` 精确相等，但两边观测值均只有 `5`。Push2 `f118` 的已存含义本身就是与 Ulist `f107` 的既有关系标注，缺少独立语义锚；因此该结果只能确认关系复现，不能解出编码含义。按既有 [`f107/f118 逐来源核验计划`](../f118_ulist_source_semantics_plan.md)，两个 Ulist 路径仍不在本裁决中定案。

对未知的 Ulist `f63`，用同一批 140 个日期合格的同股同日行，将其与 Push2 响应中 100 个数值型 `f*` 路径逐一比较。100 条路径的精确匹配数和 `max(0.01, 0.5% × max(|a|, |b|))` 近似匹配数均为零。汇总见[`f63 同源接口数值交叉表`](../research/20261129_ulist239_f63_push2_numeric_crosswalk.csv)。这只排除当前观测值上的直接等值/窄容差别名，不排除公式关系，也不定义 `f63`；它继续保持未知。

2026-11-28 的全历史碰撞报告中，`ulist239.f63` 仍有 92 条相关性方法候选。88 条候选只给出相关性或逐股时间序列相关，没有给出字段定义、精确关系或可区分的固定换算；它们已按 `insufficient_evidence` 逐项记录。另 4 条候选已按各自历史决定保留。该处理只关闭这轮候选审阅，不改变 `f63` 的未知状态。
