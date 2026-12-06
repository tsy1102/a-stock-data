# 2026-12-06 第 72 轮未知字段破解记录

## 本轮范围与结论

本轮先按用户要求重新评估东财冷却与单独补采，再使用保留期内 KPH `market_emotion_kph` 的历史响应破解三个精确字段。自然日为 2026-12-06（周日），此前例行采集目标数据日为最近已完成交易日 2026-12-04；本轮未新增采集或对东财发请求。

## 东财冷却复核

- 代码将主 Push2/Push2His 别名、Push2Delay、Push2EX 分成不同主机风险组；其他 Eastmoney 主机不受这些组冷却。各组速率不同，但仍共用东财全局最小请求间隔。
- 信号策略不同：无 HTTP 状态远端断连只给触发主机组固定 5 分钟暂停且不升级；429 遵从 `Retry-After`，无该头时按组内重复信号退避；同组连续 3 次 403 才触发；DNS/TLS 错误不认作 IP 封禁。
- 已有 2026-12-04 目标日记录显示，Push2Delay `/stock/get`、`/ulist.np/get`、`/clist/get` 都在冷却自然到期后获准发出真实首请求，但均收到无状态 `RemoteDisconnected`；资金流路径也有同日真实请求失败证据。历史成功只证明别的时段可用，未显示冷却窗口内有被挡住却本可成功的兄弟路径。
- **决定：**当前证据不能证明 5 分钟主机组保护过严，因此不缩短冷却、不将同主机规则拆到 URL 级，也不对 2026-12-04 追加单接口补采。此结论不等同于认定出口 IP 被封或接口永久不可用。详细逐请求材料见[东财复核记录](20261206_eastmoney_cooldown_review.md)。[AKShare 限流 FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)是第三方经验资料，建议 Push2 类行情接口断连后等待；[东财法律声明](https://about.eastmoney.com/home/legal)要求避免不合理或不成比例的访问负载。两者均未给出匿名接口的官方精确配额。

## KPH 三个字段

裁决对象严格限定为 `开盘红(Levistock适配)` 的 `sjdt`、`stzt`、`stdt`。不涉及 KPL 或 `市场源(market_sources)` 的同名键。固定依赖 `levistock==0.1.8` 的本机代码将 KPH `info.SJDT`、`info.STZT`、`info.STDT` 映射到上述键，并分别标注“实际跌停（非 ST）”“ST 涨停”“ST 跌停”；代码文件 SHA-256 为 `61374A7D68F057C59DD16F5B66D9055348C8622CF8676F03C4301AD81A8820B6`。第三方文档和包装代码不是 KPH 官方字段合同，开盘红官方产品介绍仅说明市场情绪使用涨跌家数、量能、涨停表现、大幅回撤和权重表现等维度，没有公开这些 API 键的正式 schema。

留存的三个请求样本来自 2026-10-23、11-04、11-17。逐批原始值如下：

| 请求日期 | `zt` | `sjzt` | `stzt` | `dt` | `sjdt` | `stdt` | 核验 |
|:--|--:|--:|--:|--:|--:|--:|:--|
| 2026-10-23 | 84 | 82 | 2 | 7 | 6 | 1 | 两组总数拆分成立 |
| 2026-11-04 | 121 | 118 | 3 | 10 | 10 | 0 | 两组总数拆分成立 |
| 2026-11-17 | 37 | 37 | 0 | 77 | 67 | 10 | 两组总数拆分成立 |

因此本轮按字段角色定案：`sjdt` 为 KPH 非 ST 跌停计数，`stzt` 为 KPH ST 涨停计数，`stdt` 为 KPH ST 跌停计数；单位均为“只”。其中 `stzt` 与已验证的 KPH `zt`/`sjzt` 三批残差完全一致；`sjdt` 与 `stdt` 的数据仅证实两字段合计等于 KPH `dt`。不将该算术一致性夸大为官方规则或 ST 名单的独立复算。

KPH 响应没有独立回显 `as_of_date`。三个 validation 均只许可请求日期对齐比较、不许可来源日期比较；请求日不冒充实际来源日，也不将这些样本转为正式日期合格的行情碰撞输入。保留证券全集、ST 分类名单与调整时点、涨跌停规则及统计时点未决；本裁决不创建映射。

原始值与文件哈希见[三批留存样本审计表](20261128_kph_market_emotion_counts_audit.csv)；完整裁决见[KPH 证据备忘录](../adjudications/20261206_kph_market_emotion_st_limit_counts.md)及[机器决定](../adjudications/20261206_kph_market_emotion_st_limit_counts.json)。

## 破解进度

- 新定案：3 个精确 KPH 来源路径。
- 新映射：0；跨源候选：0。
- 日常未验证路径：383 → 380；状态冲突：4（不变）。
- 适用 `MIN_CAPTURE_DATE=2026-10-15`；未使用保留边界前数据。

## 版本与提交

版本升级为 17.8.50。完整离线验收通过：Python 语法 322 文件、mypy 297 源文件、Black 303 文件；AxData 摘要、数据访问、字典同步、Canonical contract 和 Registry parity 闸门均通过；离线测试 1854 passed、1 skipped、52 deselected、12 subtests passed（591.14 秒）。`gen_field_dict.py --check` 与 `git diff --check` 通过。本轮只本地提交，不推送远端。
