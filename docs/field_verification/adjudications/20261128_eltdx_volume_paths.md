# 未知字段轮动第 20 轮：ELTDX `volume` 精确路径拆分

## 本轮问题与范围

注册表中 `TDX-eltdx(适配层)::volume` 是未验证的裸路径。此前记录已指出它可能同时指向 `TradeTick.volume` 与盘口档位 `volume`，但没有将实际响应路径分开。本轮仅处理 ELTDX 这一精确来源身份；不改变其他来源各自的 `volume` 释义，也不建立跨源映射。

## 采集与 Eastmoney 核查

2026-11-28 08:00 对目标数据日 2026-11-27 执行一次性缺源检查。`push2`、`em_kline_f61`、`em_fund_flow`、`ulist239` 均为 20/20、零错误；这些来源已有完整结果，运行器未重复请求。ZHB 本次实际重试 20/20，但服务端返回归档文件 `zhb_20261126.zip`，因此记录为 `partial/stale`，目标日期仍为 2026-11-27；没有将旧数据改名或当作 11/27 样本。08:00 的时间与项目三小时重探冷却不支持立即再次尝试，后续补采须在冷却后确认文件名。

东财单独核查结论：本次没有向东财重复发请求，不存在新的东财失败。11/27 收盘批次四个主要东财端点均为 20/20、零错误；11/28 幂等检查跳过它们是由于已有完整源结果，而非冷却或封禁。此前出现的 `RemoteDisconnected` 没有 HTTP 状态码，不能定性为 IP 封禁。[东方财富公开法律声明](https://about.eastmoney.com/home/legal)要求避免不合理或不成比例的高负载并保留限制访问权，但未公布可据以调高的逐端点安全速率；[RFC 6585 §4](https://www.rfc-editor.org/rfc/rfc6585#section-4)将 429 作为明确限流响应。当前样本没有 429/403，新一轮也没有复现故障，因此本轮保持 Push2 0.25 RPS 与既有端点冷却，不因缺少故障而增加探测流量。详细故障分类沿用 [`Eastmoney 断连冷却复核`](../research/20261127_eastmoney_disconnect_cooldown_review.md)。

## 保留样本审计

- 按 [`capture_retention.py`](../../../scripts/capture_retention.py) 的边界，只读 2026-10-15 及之后的样本；共 26 个 ELTDX 采集目录，覆盖 2026-10-15 至 2026-11-27。
- 26/26 批次 ELTDX 状态为 `ok`、覆盖 20/20，共 520 个股票快照；每个快照均有买档与卖档 `volume`，总计 1,040 个档位量值。值均可解析为非负数；买、卖两侧各 311 个不同值。
- 运行路径均位于 `stocks.<证券>.quote_snapshot.buy_levels[].volume` 或 `stocks.<证券>.quote_snapshot.sell_levels[].volume`。520 条记录没有 `stocks.<证券>.volume` 裸根字段，1,040 条快照审计没有 TradeTick payload。26/26 批次没有 ELTDX `as_of_date`；这些样本证明路径、序列化和覆盖，不证明来源实际行情日。
- 同批 TDX `quote_full.bid1_vol` / `ask1_vol` 有 956 组可比较值，其中 951 组相等、5 组不等、84 组不可比较；5 组差异全部出现在 11/19。11/19 两源抓取时间相隔约 5 秒，但来源日期未登记，不能断言差异是行情变动，也不能用其余相等值建立跨源映射。该对照只保留为边界线索。

逐记录结果与每批 raw/meta 摘要见 [`盘口 volume 路径审计`](../research/20261128_eltdx_quote_level_volume_path_audit.csv) 和 [`审计批次哈希清单`](../research/20261128_eltdx_quote_level_volume_path_manifest.csv)。清单包含每批 raw 与 meta 的 SHA-256；审计结果规范 LF SHA-256 为 `AUDIT_SHA256`，哈希清单规范 LF SHA-256 为 `MANIFEST_SHA256`。

## 上游契约与采集路径

固定版 [ELTDX v3.3.2 批量快照文档](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/7709-%E6%89%B9%E9%87%8F%E5%BF%AB%E7%85%A7.md)说明 `client.quotes.get_snapshots()` 返回 QuoteSnapshot 以及买一/卖一一档；其解析字段表将 `QuoteLevel.volume` 定义为档位挂单量、单位手。项目 [`collect_eltdx`](../../../scripts/capture_tcp_collectors.py) 调用该快照接口并将模型 JSON 序列化到 `quote_snapshot`；适配器仅把一档量映射为 `bid1_vol` / `ask1_vol`。因此本轮对买、卖两个完整路径分别来源契约定案为“买一档盘口挂单量，手”和“卖一档盘口挂单量，手”。这两个定案不把容器级的既有 `buy_levels` / `sell_levels` 状态当作叶字段身份，也不声称原生 TDX 线协议键名。

同一固定版[方法参考](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/METHOD_REFERENCE.md)将 `TradeTick.volume` 说明为原始数量字段：真实成交中为成交量，`status=8` 的竞价快照不赋予成交量语义；成交额公式仅对真实成交适用。项目目前没有采集 TradeTick，故登记为独立客户端模型契约字段，并明确不属于本项目当前 raw 输出。

## 裁决与注册表结果

| 精确字段路径 | 裁决 | 语义 / 单位 |
|:---|:---|:---|
| `TDX-eltdx(适配层)::quote_snapshot.buy_levels[].volume` | `verified_by_source_contract` | 买一档盘口挂单量 / 手 |
| `TDX-eltdx(适配层)::quote_snapshot.sell_levels[].volume` | `verified_by_source_contract` | 卖一档盘口挂单量 / 手 |
| `TDX-eltdx(适配层)::TradeTick.volume` | `verified_by_source_contract`，客户端模型范围 | 真实成交时为成交量 / 手；`status_raw=8` 不解释；项目当前未采集 |
| `TDX-eltdx(适配层)::volume` | `disproved / retired_legacy_path` | 仅退役无法区分上述完整身份的旧裸路径，不否定任一精确路径 |

机器决定见 [`20261128_eltdx_volume_paths_source_contract.json`](20261128_eltdx_volume_paths_source_contract.json)。`volume` 裸身份的退役证据保存在 `field_registry.json` 的 `superseded_status_evidence` 与 `adjudication_evidence` 中，并由本报告、逐批哈希清单、路径审计、采集器及固定版上游文档支撑。

本轮完成后：日常主攻未知字段 **575**（此前 576）；逐源未验证 **695**（此前 696）；registry 聚合未验证 **618**（此前 618）；冲突 **5**（此前 5）。聚合 `volume` 仍会因为其他来源状态与单位/语义不同保持冲突；这不是 ELTDX 精确路径裁决失败。数据日合格的 ELTDX 行情样本、未公开的来源实际日期以及 5 组 TDX 对照差异仍留待后续按各自问题处理。
