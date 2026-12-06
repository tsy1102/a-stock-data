# 未知字段轮动第 64 轮：ELTDX F10 请求参数与新闻字段

## 结论

按锁定的 ELTDX v3.3.2 文档/源码，完成 `TDX-eltdx(适配层)` 五个精确字段路径的来源契约核验：`bin`、`qsid`、`title`、`source`、`hitCache`。主字典日常未验证路径从 395 降至 **390**；全注册来源字段中 `unverified` 从 515 降至 **510**，状态冲突仍为 **4**。此批只确认 ELTDX 客户端结构和文档明示含义，不声称是通达信原生 wire 释义，不建立跨来源映射，也不表示日常采集已覆盖相关 F10 结构。

其中 `bin`、`qsid` 只确认它们是缓存列表请求参数及文档/客户端中的固定用法；上游没有说明其服务端功能，故不补充猜测。`hitCache` 仅限定为美股、港股 `page2` F10 网关响应标记，不能外推到 A 股 `static` 网关。具体决定见[来源契约裁决](../adjudications/20261206_eltdx_f10_request_and_news_contract.json)。

## 定案字段

| 完整来源路径 | 本轮确认 | 证据边界 |
|:--|:--|:--|
| `TDX-eltdx(适配层)::bin` | 新闻/公告/路演缓存列表请求体参数；示例值为字符串 `1` | 仅确认请求契约，不解释后端功能 |
| `TDX-eltdx(适配层)::qsid` | 同一请求体参数；锁定客户端默认值为 `tdx` | 仅确认请求契约，不猜测参数缩写/功能 |
| `TDX-eltdx(适配层)::title` | F10 新闻/公告记录标题 | 固定版字段表给出“标题” |
| `TDX-eltdx(适配层)::source` | F10 新闻/公告记录的来源标签 | 固定版字段表给出“来源”，示例值“交易所” |
| `TDX-eltdx(适配层)::hitCache` | 美股/港股 `page2` 网关的服务端二级缓存标记 | 固定版客户端注释明确条件范围；不适用于 A 股网关 |

证据来自固定版本的 [F10 新闻/公告/路演文档](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/F10-%E6%96%B0%E9%97%BB%E5%85%AC%E5%91%8A%E8%B7%AF%E6%BC%94.md)、[F10 客户端源码](https://github.com/electkismet/eltdx/blob/v3.3.2/src/eltdx/f10/client.py)和[模型定义](https://github.com/electkismet/eltdx/blob/v3.3.2/src/eltdx/f10/models.py)。文档明确 `CWSearch.tzx_rcache` 请求体含 `action`、`key`、`bin`、`qsid`；公告字段表明确 `title` 和 `source` 的含义；客户端将美股/港股 `page2` 网关与 A 股 `static` 网关区分，并标注 `HitCache`/`hitCache:true`。

## 当前采集覆盖与剩余路径

按 `MIN_CAPTURE_DATE=2026-10-15` 检查了 31 份保留期 `raw_eltdx.json`。本轮 5 条路径均未出现在这些每日原始样本中，且 `collect_eltdx` 不调用新闻/公告缓存列表接口。因此本轮是固定版本来源契约定案，不是每日采集 raw 的经验验证。

其余 10 条 `TDX-eltdx(适配层)` 未验证路径继续保留：`Count`、`eltdx`、`key`、`relatecolumn`、`reserved_zero`、`shortline_error`、`snapshot_error`、`token`、`unknown_tail_raw`、`value`。其中 `key`、`value` 等叶路径可出现在不同请求/模型上下文，现有注册路径缺少足够上下文；`relatecolumn` 虽被新闻字段表列出，文档没有解释其值语义。没有把“出现过字段名”误当成业务含义已经确认。

## 碰撞与历史数据复核

重新运行的 7 个交易日窗口覆盖 1,216 个观测字段和 565,378 条样本值；全保留期覆盖 34 个数据日、1,356 个观测字段和 2,185,941 条样本值。两份完整报告均无合格未验证目标、无新候选、无 L1/L1-C/L4 结论。该结果表示当前已日期合格且可配对的碰撞没有新证据，不表示主字典未知字段已清零。报告：[7 日窗口](../20261206/post_push2_retry/20261206_collision_report.md)及[全保留期窗口](../20261206/post_push2_retry_all/20261206_collision_report.md)。

另外复核 `ZHB-tipinfo` 的原始 `[17]`、`[18]` 列：保留期内 35 个日期 ZIP（2026-10-15 至 2026-12-04），共 197,966 行，均为 22 列；两列非空均为 0，列数异常为 0。仅新增 12-01 至 12-04 的 22,636 行也未见变化。它们仍是 `unverified` 低信息字段；恒空不能证明其占位、弃用或业务含义，继续等新样本出现有效值后再恢复碰撞。逐包 SHA-256 与计数见[归档审计 CSV](20261206_zhb_tipinfo_empty_column_archive_audit.csv)，该 CSV SHA-256 为 `39791887535b6d4f377374868d35e5dbb5bb75501c0e9a7921e96633dd3b2c0f`。

## 东财单接口补采结论

用户要求重新核查 Push2Delay 冷却边界后，09:39 对 `push2` 的 `/api/qt/stock/get` 只发出 1 个真实请求，目标证券 `600519`；远端 `RemoteDisconnected`，其余 19 股由本地 Push2Delay 组保护跳过，0 个 HTTP 403/429。现有冷却过期后首请求获准发出，故本次结果不支持“冷却误挡首请求”或“冷却过严”判断，也不能证明 IP 封禁。没有数据增益，本数据日不再请求。保持各主机组分离、全局限流和 5 分钟无状态断连保护。完整复核见[东财冷却记录](20261206_eastmoney_cooldown_review.md)。

## 本轮收尾

- 注册表裁决由 `apply_collision_adjudications.py` 预览后应用，确认 `source_contract_verified=5`、`mappings_added=0`；生成视图由工具重建。
- 主字典日常未验证字段：**390**；状态冲突：**4**。未解决的 ELTDX 路径不因同名、猜测或单次失败而判定。
- 本轮版本升级为 `17.8.43`；所有本地改动提交后保持不推送。
