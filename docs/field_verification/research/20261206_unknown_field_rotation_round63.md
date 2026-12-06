# 未知字段轮动第 63 轮：ELTDX F10 响应与公告记录契约

## 结论

依据项目锁定的 ELTDX v3.3.2 客户端文档和解析器，核验 `TDX-eltdx(适配层)` 下 13 个 F10 响应结构及新闻/公告记录字段。裁决将它们限定为 ELTDX 客户端契约，不声称是通达信原生 wire 字段定义，不建立跨源映射，也不表示当前日常 raw 已覆盖这些结构。

主字典日常未验证路径从 408 降到 395；状态冲突仍为 4。注册表裁决工具报告 `source_contract_verified=13`、`mappings_added=0`。其他字段不因这批文档定义而自动升级。

## 核验字段

| 来源字段 | 登记含义 |
|:--|:--|
| `ColName` | F10 原始结果表的列名数组；供客户端生成字段列名 |
| `Content` | F10 原始结果表的行数据数组，不表示新闻正文 |
| `ErrorCode` | 服务端原始错误码；客户端将其解析为 `error_code` |
| `ResultSetKey` | 原始结果表标识；客户端映射到 `key`，缺省时生成 `table0`、`table1` 等键 |
| `action` | 新闻/公告/路演缓存列表请求体的操作字段；文档示例值为 `get`，不是业务事件动作 |
| `columns` | F10 客户端模型中的原生列名序列 |
| `entry` | 实际调用的 TQLEX Entry |
| `error_code` | 从服务端 `ErrorCode` 解析后的整数或空值；0 或空值对应客户端成功状态 |
| `issue_date` | 新闻/公告记录的发布日期；公告字段表明确标为发布日期 |
| `rec_id` | 新闻/公告记录标识；未推断其跨 Entry 唯一性 |
| `redistime` | 新闻/公告记录的入库/分发时间；与 `issue_date` 分列 |
| `row_cells` | 每行带列位置的单元格序列，用于保留重复列名情况下的值位置 |
| `tableid` | 新闻/公告记录的来源表标识；未解释内部编码 |

定义来自 ELTDX v3.3.2 的 [F10 返回结构文档](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/F10_7615.md)、[新闻公告路演文档](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/F10-%E6%96%B0%E9%97%BB%E5%85%AC%E5%91%8A%E8%B7%AF%E6%BC%94.md)及[固定版解析器](https://github.com/electkismet/eltdx/blob/v3.3.2/src/eltdx/f10/client.py)。例如，公告样例中的 `issue_date` 与 `redistime` 分别为 `2026-05-26 00:00:00` 和 `2026-05-25 18:27:27`，不能合并为同一种日期。

完整来源契约及逐字段证据见[裁决 JSON](../adjudications/20261206_eltdx_f10_response_contract.json)。

## 每日采集覆盖边界

按保留起点 `2026-10-15` 检查了 31 份 `raw_eltdx.json`，没有命中本轮 F10 原始键和新闻记录字段。当前 `collect_eltdx` 不调用 `client.f10.announcements()`、`news()` 或 `cache_list()`；部分 Helpers 内部如何获取主题信息不构成本轮新闻/公告结构的 raw 样本。因此这 13 项只由固定版本客户端契约确认，不冒充每日采集字段，也不作为数值碰撞样本。

尚未核验的 15 个 `TDX-eltdx(适配层)` 路径为：`Count`、`bin`、`eltdx`、`hitCache`、`key`、`qsid`、`relatecolumn`、`reserved_zero`、`shortline_error`、`snapshot_error`、`source`、`title`、`token`、`unknown_tail_raw`、`value`。其中部分字段仍有路径归属或跨上下文身份歧义，继续按精确路径轮动。

## 2026-12-06 采集与东财冷却复核

当天默认采集已于 01:46 运行，目标数据日为周五 `2026-12-04`；没有重复运行全量采集。08:07 执行 `.\scripts\run_with_system_python.ps1 scripts\capture_field_probe.py --date 20261204 --only zhb`。该步骤使用本地 `cache/zhb/zhb_20261204.zip`，补齐后的 raw 和 meta 均标记 `as_of_date=20261204`、20/20 股票、`freshness=current`；补采前后 zip SHA-256 均为 `54DA4194FB00C4796E7F2E1ECB7AA0D767384D76A2F743E95C1B1A1DAFFF2D07`，没有触发新的 ZHB 上游下载。

按用户提出的疑问重新核对东财策略并只对一条此前没有实际请求的参考路线续采：

- `push2` / `push2his` 归入主 Push2 风险组，组内速率上限 0.25 RPS；`push2delay` 和 `push2ex` 分组独立，分别为 1.0 和 0.6 RPS；所有东财主机仍共用全局请求间隔。
- 一次无状态 `RemoteDisconnected` 只让当前规范化主机组冷却 5 分钟，不升级时长。HTTP 429 遵从 `Retry-After`，重复明确 429 才按组退避；同组连续 3 次 403 才冷却。DNS/TLS 失败不等同封禁响应。
- 持久状态检查时，既有 5 分钟记录均已到期。08:17 对 efinance `get_base_info` 的首个 `600519` 请求实际放行，但收到远端无 HTTP 状态断连；路线余下 19 股由本地 Push2 主机组保护跳过。摘要为 `failed`、0 个成功、19 个冷却跳过、0 个 HTTP 403/429。这个结果说明已过期冷却没有挡住首请求；远端仍断连，不能据此确认 IP 封禁。
- 定向续采前后逐请求 gzip 比对为 2,080 行到 2,082 行：所有旧请求事件都保留，仅旧 `efinance_summary` 汇总行被新汇总替换；新增两条 `get_base_info` 请求结果（首请求断连、下一只本地冷却）。没有丢失此前成功样本。
- Push2Delay 的 Ulist 04:13 补采已为 13/20 成功后断连；08:17 的 Push2 `/stock/get` 又显示不同路由表现。不同路线确实不能互相外推，但没有观测到同一断连窗口内被冷却挡住的兄弟路径随后成功。故保留 5 分钟主机组保护，不改为 URL 级冷却，也不再对本数据日追加东财请求。

完整证据见[东财冷却范围复核](20261206_eastmoney_cooldown_review.md)、[`20261204` 参考采集摘要](../20261204/reference_repository_capture_summary.json)和[逐请求记录](../20261204/reference_repository_capture.jsonl.gz)。
