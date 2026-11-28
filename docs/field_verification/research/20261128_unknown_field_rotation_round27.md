# 未知字段轮动第 27 轮：CLS 昨涨停股次日表现

## 本轮定案

本轮核对 CLS 子响应 `raw_market_sources.json → cls_market_emotion` 中三个完整字段路径：

- `市场源(market_sources)::performance`：定案为昨日涨停股次日平均涨跌幅/表现值，单位为接口原样百分比文本。
- `市场源(market_sources)::profit_ratio`：定案为昨日涨停股次日收盘获利比例，单位为接口原样百分比文本。
- `市场源(market_sources)::up_open_ratio`：定案为昨日涨停股次日高开比例，单位为接口原样百分比文本。

来源内证据、逐条理由与明确未定案的计算边界见[裁决说明](../adjudications/20261128_cls_yesterday_limit_up_metrics.md)和[机器决定](../adjudications/20261128_cls_yesterday_limit_up_metrics.json)。保留期内 26 个 CLS 收盘响应均有三个字段值；26 个响应的实际来源日期仍未确认，不从目录名或运行日推定。18 个旧样本没有逐单元元数据，8 个新样本的 CLS 采集单元为 `ok`。父 `market_sources` 的唯一 `partial` 错误在 `kpl_sentiment.__error__`，不影响 CLS 子响应。

`performance` 的 8 组独立公开统计值均支持平均次日涨跌幅语义，最大差 0.11 个百分点；残差不归因为舍入。`profit_ratio` 的两组独立收红比例分别为 66.7%/84.6%，CLS 原值为 67%/85%。`up_open_ratio` 的 3 条 CLS 来源公开报道与 raw 值逐字一致，但没有完整股票级开盘价复算。因此三字段的业务角色和百分比文本单位已定案，精确过滤集合、分母、舍入/算法及“高开”阈值仍未知；这些边界不改变字段角色。本轮不写入 `mappings`，不新增来源日期规则，也不动同名其他来源字段。

26 批 raw/meta 哈希及所有比较行见[审计 CSV](20261128_cls_yesterday_limit_up_metrics_audit.csv)，规范 LF SHA-256：`71c7069b890fcfa83b98c20f17f2f3a502370796711a998cefd5e4875e4e4e23`。

## 采集与东财状态核查

2026-11-28 的一次性运行在已存在的 `20261127` 目标数据日目录执行了 ZHB-only 刷新；该目录中东财行情、资金流、ulist239 和 push2 的完整收盘数据来自 2026-11-27 16:49–16:54 的采集。`em_kline_f61`、`em_fund_flow`、`ulist239` 和 `push2` 均为 `ok`，各自 20/20 预期证券收到、错误与缺失均为 0。因目标数据日已有完整东财样本，本轮未做重复补采。

## 破解队列变化

- 日常来源路径未验证：563 → 560。
- 全部来源未验证路径：683 → 680。
- 来源内已验证路径：1,945 → 1,948。
- 聚合歧义 204、聚合定义不完整 141 不变。

## 验收

完整离线维护验收 `scripts/run_offline_checks.ps1` 通过：Python 语法检查 302 个文件、mypy 279 个源文件、Black 检查 285 个文件、AxData 摘要、数据访问收口、字典与附录同步、canonical contract、registry 双重 parity 均通过。离线测试结果为 1,715 passed、1 skipped、52 deselected、12 subtests passed；52 个 `real_network` 用例按默认离线策略排除。本轮 `git diff --check` 通过。完成本轮后仅在本地提交，不推送远端。
