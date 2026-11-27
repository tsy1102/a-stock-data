# 未知字段轮动第 16 轮：Fuyao `close_price` 契约核验与当日采集复核

审计日：2026-11-28（Asia/Shanghai）。本轮先核对当日采集状态，再按最近完整碰撞窗口轮动一个主字典未知路径；不将尚未确认来源日期的 L4 数值重叠当作定案。

## 1. 当日采集与东财来源

- 11 月 28 日 04:xx 执行一次默认采集入口，目标数据日为 2026-11-27。采集器发现 11 月 27 日已有完整盘后快照，按同数据日幂等规则跳过主源请求，只刷新字段覆盖摘要；没有强制重采。
- 今晨 00:14 的前次记录是 `--only push2ex --only-unit push2ex.limit_up_pool` 定向补采，不是完整采集。完整主快照来自 11 月 27 日盘后。
- 最新实际来源状态中，Eastmoney `push2` 20/20、`em_kline_f61` 20/20、`em_fund_flow` 20/20、`datacenter` 20/20、`event_dc` 20/20 均为 `ok`、无缺股和请求错误；Push2EX 定向补采为 `ok`，涨停池 417/417。`macro_dc` 请求成功但返回 0 条，属于空结果，不是网络错误。当前没有东财缺采需要再次补请求。
- ZHB 实际数据日为 2026-11-26，目标数据日为 11-27；运行时未到北京时间 08:00，故按规约跳过。不得将旧 ZHB 样本当作 11-27 数据；当天 08:00 后如仍需最新 ZHB，可用同一目标数据日单源补采。
- 当前代码仍按来源风险分组限流：Push2 家族 0.25 RPS、Push2EX 0.6 RPS、DataCenter 1.0 RPS，并受东财全局间隔约束。东方财富公开法律声明要求避免不成比例的高负载，但未公布 Push2 安全 RPS；RFC 6585 明确 429 可表示限流且可带 `Retry-After`，同时服务器也可能直接丢弃连接。最新成功样本没有支持提速的证据，因此本轮不放宽限流、不做额外健康探测；继续保留按错误类型和端点范围处置的现行规则。参考[东方财富法律声明](https://about.eastmoney.com/home/legal)、[RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html)及[东财断连冷却策略复核](20261127_eastmoney_disconnect_cooldown_review.md)。

## 2. 碰撞报告与目标筛选

报告：[碰撞 Markdown 报告](../20261128/round16_postcapture/20261128_collision_report.md)。本轮完整 JSON 碰撞报告是可重建的本地采样产物，按 `.gitignore` 规则不入库；本地文件 SHA-256 为 `7bb00c527e06f7c01b65d946474db19c73438d8176d307905cf136c6adf67747`。

- 完整性为 `complete`；使用 6 个采集目录、7 个有效交易日、1,391 个字段和 434,268 条样本值。
- 首版碰撞报告把 7 个运行路径都显示为 `unverified` 主攻目标；第 17 轮追踪筛选代码后发现，其中只有 `ulist239.f63` 是当前主注册表精确未验证路径。`ulist239.f145` 为状态冲突；`kpl.raw_columns.col_02`、`event_dc.ipo_calendar[].PE_TTM` 和三个 `st_list.*` 路径没有对应的精确未验证 registry 身份。第 17 轮已修复默认目标范围，并用新报告复核；详见[范围修正记录](20261128_unknown_field_rotation_round17_scope.md)。
- 首版报告的 4 条 L4 全部涉及未登记的 `kpl.raw_columns.col_02` 与 Push2EX 涨停池字段；相关配对标为 `date_unconfirmed`，共 546 条日期未确认配对。它们不能用于语义定案，也不计为主字典未知目标。
- 本轮无新 L1/L1-C 候选。47 条方法线索主要是 `ulist239.f63` 对成交金额/量字段的单日相关；上一轮已排除“开盘金额”直译及固定倍率，当前窗口没有共享样本留出验证，不重复将相关性当作定义证据。

## 3. `同花顺-fuyao::close_price` 定案

- 官方 Fuyao API 文档将 `GET /api/a-share/prices/historical` 的 `data.item[]` 定义为 `PriceBarItem`，其中 `close_price` 类型为 number，含义为“收盘价”。
- 项目 `stock_common/sc_fuyao.py` 的 `EP_KLINE` 指向该端点；`get_fuyao_kline` 将请求结果交给 `_items`，后者直接返回 `data.item[]`，字段名不变。该函数公开导出，但当前没有内部调用方。
- 保留期起点 2026-10-15 后的 26 个 `raw_fuyao.json` 快照中，`close_price` 键出现 0 次。逐批文件 SHA-256 与路径扫描见[路径审计 CSV](20261128_fuyao_close_price_capture_path_audit.csv)，规范 LF SHA-256 为 `0b7a19176bd4511b7ec4547f804315d78ee27e2f6ed0a4e1d7c2f2a743f8d577`。
- 按官方来源契约确认 Fuyao 路径语义。单位、复权口径、实际来源日期、更新频率仍未知；不声明本项目采集到过数值、不创建跨源映射。聚合字段中的 Levistock 等其他来源仍需各自核验。

## 4. 本轮结果

本轮正式验证 1 条来源路径：`同花顺-fuyao::close_price`。未验证源路径从 577 减至 576；聚合 `close_price` 仍包含未决来源，不能整体标为已验证。

- 当前日常待破解来源路径为 576 条；本轮碰撞报告的主攻目标为 7 项（4 条 L4 仅作日期未确认的诊断线索）。这两个统计口径不同：前者是 registry 中所有日常未验证路径，后者是本次 7 日碰撞窗口筛出的目标数。
- 完整离线验收通过：语法 302 文件、mypy 279 文件、Black 285 文件、数据访问/文档同步/canonical contract/registry parity 全部通过；离线测试 `1713 passed, 1 skipped, 52 deselected, 12 subtests passed`，耗时 463.48 秒。Registry parity 对照数量为 `2088/2704/354`，来源契约裁决 270 条、经验语义 237 条均通过。
- `git diff --check` 通过。保留当日采集器刷新过的 AxData 与 Levistock 校验时间戳；采集内容及校验结论没有变化。验证后将本轮裁决、生成视图、碰撞报告与研究记录本地提交，不推送远端。
