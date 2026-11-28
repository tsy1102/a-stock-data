# 未知字段轮动第 23 轮：KPL MoodNumCount 涨跌与跌停计数

## 本轮结论

来源内定案三项精确 raw 字段：

| 注册身份 | 精确采集键 | 结论 | 单位 |
| --- | --- | --- | --- |
| `市场源(market_sources)::SZJS` | `kpl_up_down.__raw_response__.list.SZJS` | 市场上涨股票家数 | 只 |
| `市场源(market_sources)::XDJS` | `kpl_up_down.__raw_response__.list.XDJS` | 市场下跌股票家数 | 只 |
| `市场源(market_sources)::DTJS` | `kpl_up_down.__raw_response__.list.DTJS` | 市场跌停股票家数；复用已定案 KPL `dt` 的 canonical | 只 |

项目适配器请求 `MoodNumCount` 并把三个整数分别映射到 `rise_num`、`fall_num`、`dt_num`。本轮不是跨源映射，也不把同拼音键的 `开盘啦(kpl)::SZJS/XDJS/DTJS` 自动合并；这三条仍未验证。完整证据、官方功能页与第三方接口说明的证据边界见[实证裁决](../adjudications/20261128_kpl_moodnumcount_counts_evidence.md)、[机器决定](../adjudications/20261128_kpl_moodnumcount_counts.json)和[逐批 raw/meta 哈希审计](20261128_kpl_moodnumcount_counts_audit.csv)。

## 样本与日期边界

- 扫描保留边界 `MIN_CAPTURE_DATE=2026-10-15` 后 26 个有 raw/meta 的批次。10/15 旧归档没有 MoodNumCount 原始键，排除；10/16—11/27 共 25 个完整 `errcode=0` 响应，三个 raw 键均存在。
- 三条 raw 值与适配器归一化字段逐批 25/25 完全相等；无 raw 到适配值反例。`DTJS` 与同批 KPL `RiseFallAnalysis.info[0][1]` / 已验证 `kpl_broken_ratio.dt` 25/25 完全相等。
- `RiseFallAnalysis` 日期标签 25/25 与该批 `meta.data_date` 一致；`MoodNumCount.list` 本身没有日期字段，所以不登记其 `as_of_date`，也不把同次采集或目录日期当作来源日期继承证明。日期原值与捕获自然日分列留档。
- 11/27 的 KPL raw 为 `SZJS=5382`、`XDJS=181`、`DTJS=0`；中国证券报 11/28 对 11/27 收盘报道的上涨/下跌数分别也是 5382/181，提供一次公开逐值核对。该报道涨停数 426，而 KPL 同日 `ZTJS=417`，故不据此推断 KPL 与外部市场数据拥有完全相同的证券范围或统计口径。
- 开盘啦官方说明支持产品层“涨跌家数”和“跌停类别”；API 键级对应的公开线索来自社区维护的旧版 `w43` 接口表，不当作官方契约。结论限定在当前项目 `w44` / `5.23.0.4` 适配路径及已审计样本，样本不保存逐批请求参数，不能外推其他版本。

## 本轮未确认

未确认证券全集及沪深/北交所覆盖、停牌/平盘/特殊证券处理、涨跌幅规则、精确刷新时点和 MoodNumCount 自身的数据日。未更新 `source_lineage.json`、`temporal_policy.json`、采集路由、报告口径、限流或缓存。相同短代码 `开盘啦(kpl)` 记录仍未验证，所以聚合 `unverified` 总数不变，避免把来源身份相近误当成证据。

## 队列变化

- 日常主攻未知：572 → **569**。
- 全部来源路径 `unverified`：692 → **689**。
- 聚合字段 `unverified`：616 → **616**；同码的另一来源记录仍未验证，本轮不跨源合并。
- 逐源 `conflict` 仍为 5；聚合 `conflict` 仍为 205。

## 验收

完整离线验收 `scripts/run_offline_checks.ps1` 通过：语法 302 个文件、mypy 279 个文件、Black 285 个文件、数据访问/字典同步/canonical contract 均通过；Registry parity 为 243 条来源内实证、0 项问题；离线测试 **1714 passed, 1 skipped, 52 deselected, 12 subtests passed（477.39 秒）**。首次全量运行发现 registry parity 测试中的固定 verified 清单未包含本轮三条新裁决；补齐同一测试的身份、路径、证据文件与 25/25 计数断言后，定向回归 1/1 通过并重跑全量成功。此项是测试期望同步，不是采集或字段逻辑缺陷。

本轮完成后本地提交，不推送远端。
