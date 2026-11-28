# 未知字段轮动第 28 轮：开盘红 KPH 市场计数

## 本轮结论

本轮处理开盘红 KPH 的五条独立来源路径，已按来源内语义完成定案：

- rise_num：KPH 按请求交易日返回的上涨股票计数。
- fall_num：KPH 按请求交易日返回的下跌股票计数。
- zt / dt：KPH 涨停总数 / 跌停总数。
- sjzt：KPH 非 ST 涨停股票数。

详细定义、精确原始键映射、样本资格与未决边界见[来源内实证裁决](../adjudications/20261128_kph_market_emotion_counts.md)及[机器决定](../adjudications/20261128_kph_market_emotion_counts.json)。本轮没有建立跨源映射，也未改动 KPL 或市场源(market_sources) 中的同名路径。

## 今日采集与东财检查

2026-11-28 的一次性采集已运行，目标数据日为 2026-11-27。运行使用现有目录完成 ZHB-only 刷新，没有重复执行全量采集。此前归档的东财行情、资金流、Ulist239 与 Push2 四个来源均为 ok，各自覆盖 20/20 只预期证券，错误和缺失为 0，因此没有东财补采必要。

当日 Levistock 候选轮换记录选择的是 CLS 板块行业探针，而非 KPH 市场情绪；为遵守每日候选轮转，不对 KPH 做额外重复探测。本轮因此使用保留边界内已有的 3 个 KPH 历史响应。

## 证据与边界

- 固定 levistock==0.1.8 客户端精确把 KPH 原始键 info.SZJS / XDJS / ZT / DT / SJZT 映射到本轮五条输出路径。该客户端字段表不是 KPH 官方 API schema；项目适配器、原始候选响应和代码哈希均已登记。
- rise_num、zt、dt 三个路径的三日请求样本与实际打开的同日期公开页面计数逐值一致；sjzt 在 2026-11-04 与“全 A 非 ST 涨停 118”公开数字吻合，且三批都满足 zt-sjzt=stzt。三批还都满足 dt=sjdt+stdt。
- fall_num 两日公开数据逐值一致；2026-10-23 KPH 为 907，东方财富新闻为 909。差值保持未解释，不按舍入处理，也不推断统计范围。该路径仅定案“下跌股票计数”角色。
- 三个 KPH 响应都不回显来源实际数据日。验证记录均为 eligible_for_request_aligned_comparison=true、eligible_for_date_comparison=false；请求日只用于此次研究对齐，不转为正式 as_of_date，不进入碰撞日期锚。
- 市场证券全集、停牌/平盘处理、ST 识别、涨跌停规则和统计时点未公开。网页搜索还发现其他统计汇总，但 RXData 和 Lianban 页面在 Chrome 中连接关闭，未重试，也未将搜索摘要作为证据。

每批候选原始值、公开页值及 raw/validation/meta SHA-256 见[逐批审计表](20261128_kph_market_emotion_counts_audit.csv)，实际 Chrome 页面和访问时间见[网页核验记录](../adjudications/public_web/20261128_kph_market_emotion_counts.md)。

## 破解队列变化

- 日常来源路径未验证：560 → 555。
- 全部来源未验证路径：680 → 675。
- 全部来源来源内已验证路径：1,948 → 1,953。

## 验收

`.\scripts\run_offline_checks.ps1` 全部通过：Python 语法 302 个文件、MyPy 279 个源码文件零错误、Black 检查 285 个文件零需格式化、数据访问与字典同步闸门通过、Canonical contract 与 registry 双重 parity 通过；离线测试 1,715 passed、1 skipped、52 deselected、12 subtests passed。52 个 `real_network` 用例按默认离线规则排除，本轮公开网页核查另行完成。仅本地提交，不推送远端。
