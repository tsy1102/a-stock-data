# Fuyao `turnover_ratio_pct` 来源契约定案

## 裁决

定案 `同花顺-fuyao::turnover_ratio_pct`：换手率，以百分数原值返回，单位 `%`。该叶字段在 Fuyao 官方契约列于 A 股跌停池、涨停炸板池和场内基金行情快照三个端点；本项目当前保留 raw 样本只覆盖前两个股票池端点。此决定不创建其他来源的映射，也不声称项目调用了场内基金行情快照接口。

## 证据

1. 同花顺 Fuyao 官方完整契约 `https://fuyao.aicubes.cn/llms-full.txt` 于 2026-11-27 可直接获取（HTTP 200）。其 `limit-down-pool`、`limit-break-pool` 和 `fund/market/snapshot` 响应字段表均将 `turnover_ratio_pct` 定义为换手率，数值按百分数原值表达；项目保存的官方契约镜像在 `docs/verify/fuyao_api_full.md` 第 953、977、1770 行可复核。
2. 项目适配器 `stock_common/sc_fuyao.py` 将跌停池和炸板池分别路由至官方两个端点；`get_fuyao_limit_pool()` 保留响应 `data.item[]` 键。25 个保留日期目录中，跌停池 21 批非空、509/509 个值为数值；炸板池 24 批非空、740/740 个值为数值。逐批审计及输入哈希见 `docs/field_verification/research/20261127_fuyao_turnover_ratio_pct_samples.csv` 与同名 manifest。
3. 样本所对应接口的 `source_as_of_date` 未确认，故样本仅证明项目实际路径、键覆盖和数值形态；没有把它们用于日期碰撞、来源同一性或跨源等价推断。字段意义与单位来自提供方当前官方契约。

## 边界

- 本裁决确认官方契约中同名字段的来源内语义，不新增 `mappings`。
- 场内基金快照只由官方契约定义支持；项目采集样本没有覆盖该接口。
- 不推断换手率计算公式、分母股本口径、刷新时点或报告使用口径。
- 未将其他来源的 `turnover`、`turnover_ratio` 等相似字段并入本身份。
