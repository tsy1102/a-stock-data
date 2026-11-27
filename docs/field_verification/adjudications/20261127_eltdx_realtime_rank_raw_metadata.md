# ELTDX `0x054b` 分类行情原始字段角色定案（2026-11-27）

## 裁决

依固定 ELTDX v3.3.2 的 `CategoryQuoteRecord` 输出契约，确认五个字段在项目实时排行原始记录中的角色。这里的上游是 ELTDX 适配层文档与实现，不是通达信官方对 `0x054b` 原生协议的字段释义；字段的内部协议值仍按下表保留为原始值。

| 字段 | 适配层契约含义 | 单位 / 口径 | 已知边界 |
| --- | --- | --- | --- |
| `neg_price_raw` | 负现价口径原始值 | 协议原始整数 | 未公开转换公式，不等同已解出的现价 |
| `after_outer_raw` | 外盘后的保留协议原始整数 | 协议原始整数 | 未公开业务含义 |
| `status_or_sort_raw` | 状态/排序辅助原始码 | uint16 原始码 | 未公开枚举及业务规则 |
| `extra_pair_raw` | 附加字段组原始字节 | 10 字节 | 内部子字段未公开 |
| `extra_meta_raw` | 扩展原始字节 | 24 字节 | 内部子字段未公开 |

不据字段拼写或样本值推导价格公式、状态码表、隐藏子字段或业务单位；不建立跨来源映射。

## 契约与项目路径

固定上游版本的[分类行情文档](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/src/eltdx/docs/methods/7709-%E5%88%86%E7%B1%BB%E8%A1%8C%E6%83%85.md)列出 `CategoryQuoteRecord` 字段角色；[固定协议解析源码](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/crates/eltdx-protocol/src/commands/quotes.rs)确认三个标量原始值的解析顺序/类型以及两个扩展数组的长度。`RealtimeRankRow.raw` 保存该 `CategoryQuoteRecord`，项目 `collect_eltdx()` 调用 `client.helpers.realtime_rank()` 并递归序列化，因此五条路径精确落在：

```text
client.helpers.realtime_rank().rows[*].raw.<field>
  -> raw_eltdx.global_helpers.realtime_rank.rows[*].raw.<field>
```

该映射只确认 ELTDX 适配层保存的字段，不声称原始通达信协议已经完成位级解码。`neg_price_raw`、`after_outer_raw` 和 `status_or_sort_raw` 的名称/位置及上游描述均不足以推导数值变换。`extra_pair_raw`、`extra_meta_raw` 在全部样本中为零字节，也只按契约确认其字节数组角色。

## 保留期样本审计

依 [`capture_retention.py`](../../../scripts/capture_retention.py) 的保留边界，使用 ELTDX 状态为 `ok`、`n_expected` 为正整数且 `n_received == n_expected` 的 24 个批次。每批包含 80 条 `realtime_rank` 记录，共 1,920 条；采集目录与 `meta.data_date` 一致，raw/meta 哈希与前轮固定批次清单一致。五条路径均在 1,920/1,920 行非空，结构类型与不同值数为：

- `neg_price_raw`：整数，1,287 个不同值。
- `after_outer_raw`：整数，27 个不同值。
- `status_or_sort_raw`：整数，272 个不同值。
- `extra_pair_raw`：20 位十六进制字符串，对应 10 字节；1,920 行均为零字节。
- `extra_meta_raw`：48 位十六进制字符串，对应 24 字节；1,920 行均为零字节。

逐批 `raw_eltdx.json` 与 `meta.json` SHA-256、字段覆盖和类型明细见[机器审计文件](../research/20261127_eltdx_realtime_rank_raw_metadata_audit.json)，其规范 LF SHA-256 为 `684e0d542b2179830a4fa75fde704bf580bf7cbab6a054a06d1d036a5538ad55`。2026-10-19 因缺少有效完整性计数而排除。审计保留并展示来源日期元数据，但不把目录日期或采集时刻当作 `as_of_date`；这些字段的结构角色不依赖行情数据日。

## 未纳入字段

`tail_raw` 暂不并入本次裁决：保留样本中它同时出现在 `stocks[*].quote_snapshot.tail_raw` 与 `global_helpers.realtime_rank.rows[*].raw.tail_raw`，分别属于 `QuoteSnapshot` 和 `CategoryQuoteRecord`。当前注册身份未按这两个完整路径拆分，直接用单一叶名裁决会掩盖身份边界。它和其它未验证路径保持原状态，待精确路径核对后再处理。

结构化决定见[机器裁决文件](20261127_eltdx_realtime_rank_raw_metadata.json)。本轮将五条现有来源身份更新为 `verified_by_source_contract`；不修改采集逻辑，不新增跨源映射。
