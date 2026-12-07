# 未知字段轮动第 101 轮：ELTDX TradeTick 尾部字段契约

## 范围与来源版本

只审查 TDX-eltdx(适配层) 的两个完整注册身份：unknown_tail_raw、reserved_zero。项目 requirements.txt 锁定 eltdx==3.3.2；本轮只使用该固定版本文档，不以当前 main 分支的新文档代替锁定版契约。

锁定版 7709 当日 09:25 正式撮合文档将返回模型标为 TradeTick，并列出 `unknown_tail_raw` 与 `reserved_zero`。文档明确将两者称为“协议尾部字段，可能为 None”。

## 证据边界

- `client.trades.opening_match_today` 使用 0x0fc5；历史 `opening_match_history` 使用 0x0fc6，二者返回 TradeTick。裁决只确认 ELTDX v3.3.2 的客户端模型字段角色，不宣称它们是原生 TDX wire schema 中的官方字段释义。
- 对 `unknown_tail_raw`，只登记“协议尾部字段，可能为 None”；具体字节/数值编码和业务含义仍未公开，继续保持未知。
- 对 `reserved_zero`，文档只登记其为协议尾部字段且可能为 None。不得从标识符名称推断它必定恒为 0，也不登记未被文档说明的值域。
- 既有保留期结构审计覆盖 2026-10-15 至 2026-12-04 的 31 个 ELTDX raw/meta 批次，没有 TradeTick 样本；当前日采集器也不调用成交明细/09:25 接口。因此本轮没有项目日频数值样本或跨字段碰撞证据。既有逐批哈希与路径检查见 [第 61 轮 ELTDX 模型采集覆盖清单](20261204_r61_eltdx_model_capture_manifest.csv)。
- 不新增跨源映射、不修改采集路由/限流/缓存、不把其他 TDX 或行情来源的同名字段当作证据。

## 本轮裁决

| 来源字段 | 锁定版契约结论 | 未解决范围 |
|:--|:--|:--|
| `TDX-eltdx(适配层)::unknown_tail_raw` | TradeTick 协议尾部字段，可为 None | 尾部值具体编码与业务含义 |
| `TDX-eltdx(适配层)::reserved_zero` | TradeTick 协议尾部字段，可为 None | 是否恒为零、值域和独立含义 |

两项均按 `verified_by_source_contract` 记录，主字典说明保留未解决部分。结论来自 [ELTDX v3.3.2 固定版文档](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/7709-%E5%BD%93%E6%97%A50925%E6%AD%A3%E5%BC%8F%E6%92%AE%E5%90%88.md) §返回字段与接口返回模型定义。

## 队列变化

- 日常未知字段：359 → **357**。
- `TDX-eltdx(适配层)` 来源字段 `unverified`：479 → **477**；现有 4 条状态冲突不变。
- 本轮没有业务行情字段通过数值碰撞定案；完成的是两个精确客户端模型路径的有限契约确认。
