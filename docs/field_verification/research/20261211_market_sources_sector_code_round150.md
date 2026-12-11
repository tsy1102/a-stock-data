# 未知字段轮转第 150 轮：KPL `sector_code` 来源内核定与旧路径清理

日期：2026-12-11。基线版本：17.9.20。仅审阅保留期内本地采集材料、项目代码和公开网页；未运行采集，也未使用 2026-10-15 前的 raw、ZHB 压缩包或解析缓存。

## 结论

1. `开盘啦(kpl_limit_up_detail)::raw_columns.col_19` 是 KPL `DailyLimitPerformance` 涨停明细中的**板块代码**。项目解析器把上游 `row[19]` 同时保留为 `raw_columns.col_19` 并规范化为 `sector_code`。公开的 KPL 接口逆向文档也在同一接口的历史返回示例中将 `row[19]` 标为“板块代码”。具体分类体系与层级仍未由开盘啦官方接口文档公开，本轮不推断其属于某个行业标准。
2. `市场源(market_sources)::sector_code` 是旧聚合采集标签下的未限定字段身份。旧实现曾在 `market_sources` 聚合函数中调用同一个 KPL 明细适配器；当前正式采集入口显式以 `include_kpl_detail=False` 关闭该重复支路，并由独立 `kpl` 采集器写入 `raw_kpl.json`。保留期内 30 个成功的市场聚合批次均未输出 `sector_code`，另 2 个 partial 批次不作为缺席裁决依据。因此退役旧身份，沿用 `sector_code` canonical 指向当前 KPL 字段；不建立跨来源映射。
3. KPL 字段释义只基于 KPL 路由、KPL 自身 raw/meta、项目解析代码、公开 KPL 接口参考及开盘啦官方产品说明；本轮没有把 KPH/开盘红值用于 KPL 碰撞、日期见证或定案。

## 保留期样本审计

样本边界由 `scripts/capture_retention.py::MIN_CAPTURE_DATE` 决定，为 2026-10-15。逐批审计见同目录的 [CSV 清单](20261211_market_sources_sector_code_manifest_round150.csv) 与 [JSON 汇总](20261211_market_sources_sector_code_audit_round150.json)。

| 审计项 | 结果 | 处理 |
|:--|--:|:--|
| 含 `raw_market_sources.json` 的保留期目录 | 32 | 全部扫描完整 JSON 树 |
| 市场聚合源成功且零错误 | 30/32 | 只用这 30 批作路径缺席判断 |
| 市场聚合源 partial | 2/32：2026-10-26、2026-12-02 | 排除在路径缺席的合格批次外 |
| 合格市场聚合 raw 中 `sector_code` 精确路径 | 0 | 当前路由不再产出此旧身份 |
| 市场聚合 raw 中旧 `kpl_limit_up_detail` 根路径 | 0/32 | 明细请求已从生产聚合支路分离 |
| KPL raw/meta 成功批次 | 32/32 | `raw_kpl.trade_date` 与目录日期、meta 的 KPL `as_of_date` 均一致 |
| KPL 股票记录 | 2,456 | 覆盖 32 个来源交易日、1,291 只不同股票 |
| 非空 `sector_code` / `raw_columns.col_19` | 2,426 / 2,426 | 两路径 2,426 条逐条完全相同，0 个反例 |
| 有该字段的来源交易日 | 31 | 2026-10-15 的 30 条记录没有该路径，按路径未出现排除 |
| 不同六位数字代码 | 141 | 格式只作结构支持，不据此识别分类标准 |

KPL 数据日不是由采集时刻或目录名称推测：`collect_kpl_detail` 从各行 `zt_time` 解析来源交易日，要求本批唯一日期；审计再逐批核对 raw `trade_date`、目录目标日与 `meta.sources.kpl.as_of_date`。市场聚合源只用于判断当前完整响应结构中是否仍有旧路径，不把其采集日用作 KPL 的来源日证据。

## 路径和解析器核验

- 当前 `scripts/capture_field_probe.py::build_collectors` 分别登记 `market_sources` 与 `kpl`。生产分支调用市场聚合器时明确传入 `include_kpl_detail=False`；独立 `kpl` 分支调用 `collect_kpl_detail`。
- `scripts/capture_verified_collectors.py::collect_kpl_detail` 逐个请求 `PidType=1..5`，根据 `zt_time` 验证来源交易日，再按证券代码保存记录。
- `stock_common/sc_kpl.py::get_kpl_limit_up_detail` 将 `row[19]` 写入 `sector_code`；`capture_raw=True` 时又以相同上游索引生成 `raw_columns.col_19`。所以两键在项目适配器内来自同一条 KPL 响应槽位，而不是两个跨源碰撞结果。
- 历史实现 `7ee347fd:scripts/capture_field_probe.py::collect_market_sources` 将 `get_kpl_limit_up_detail()` 放入聚合输出；当前生产入口和当前 raw/meta 已将其分离。此处的历史代码只用于确认旧路由迁移，不读取保留边界外样本。

## 公开网页核验及边界

- [KPL 接口参考文档](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md#L1422)展示 `DailyLimitPerformance` 的历史涨停返回示例，并将第 20 个从 1 开始展示的字段（零起始 `row[19]`）注释为“板块代码”。这是个人维护的接口逆向材料，不是开盘啦官方 schema。
- [开盘啦官方题材库说明](https://www.kaipanla.com/article/38490)说明产品内有热门板块、题材和多级分支；[官方首页](https://www.kaipanla.com/page)也展示“题材”列。这些官方页面只支持“板块/题材”产品语境，未定义 `DailyLimitPerformance` 的原始列号或代码分类体系。
- 因此最终释义限于“`DailyLimitPerformance` 涨停明细 row[19] 的板块代码”。不确认行业标准、分类树层级或是否与其他提供方的分类代码相同；不新增 mappings，不据此合并或停采来源。

## 本轮变更与队列

- 把 KPL `raw_columns.col_19` 的活动释义收窄为“开盘啦 KPL `DailyLimitPerformance` 涨停明细 row[19] 的板块代码；具体分类体系与层级未由官方接口文档确认”。字段保持 `verified`，活动 E3 证据切换到来源内证据；原有历史裁决保留在注册表历史中。
- 将 `市场源(market_sources)::sector_code` 标为 `disproved / retired_legacy_path`，保留原状态快照，并注明当前承接字段为 `开盘啦(kpl_limit_up_detail)::sector_code`（同一原始槽位另保留为 `raw_columns.col_19`）。此状态仅说明旧来源路径不再生产，不否定当前 KPL 字段。
- 日常未知字段数由 319 降至 **318**；没有新增未知路径。
- 没有改动采集器、限流或来源日期规则；没有创建跨来源映射。

