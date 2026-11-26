# ELTDX `price_delta_raw` 来源内定案

## 结论

确认精确注册身份 `TDX-eltdx(适配层)::price_delta_raw` 在项目当前采集路径中的含义：ELTDX `QuoteLevel` 盘口档位价格相对同一行情记录最新价的差分原始值。对已审计的普通 A 股盘口，`price_delta_raw / 100 = level_price - last_price`，每个原始计数对应 0.01 元。

这个缩放结论只覆盖项目当前采集的 `quote_snapshot.buy_levels` / `quote_snapshot.sell_levels`，不推广到上游其他接口中的同名成交或分时字段，也不建立跨来源映射。

## 契约与项目路径

- `requirements.txt` 固定 `eltdx==3.3.2`；研究 checkout 的 tag commit 为 `646c7a5d53cae3c243a1d6b705188fe9880a3e03`。
- 上游固定版文档 [`7709-批量快照.md`](https://github.com/electkismet/eltdx/blob/v3.3.2/docs/methods/7709-%E6%89%B9%E9%87%8F%E5%BF%AB%E7%85%A7.md) 将 `QuoteLevel.price_delta_raw` 释为相对现价的价格差分原始值；真实样例 `last_price=11.11`、档位价 `11.10`、原始差分 `-1`，支持每个原始计数对应 0.01 元。
- `scripts/capture_tcp_collectors.py::collect_eltdx` 调用 `client.quotes.get_snapshots`，将返回的 `QuoteSnapshot` 通过 dataclass 序列化写入 `quote_snapshot`。档位的 `price_delta_raw` 与 `last_price` 位于同一证券记录，采集层未改写该值。

## 保留样本复算

只使用 `scripts/capture_retention.py::MIN_CAPTURE_DATE`（2026-10-15）及之后的归档。审计脚本按每个 `raw_eltdx.json` 的证券记录提取 `last_price` 与买卖档位，使用十进制定点数计算：

```text
expected_raw = (level_price - last_price) * 100
```

| 覆盖项 | 结果 |
| --- | ---: |
| 采集数据日 | 24（2026-10-15 至 2026-11-25） |
| 证券数 | 20 |
| 盘口档位样本 | 960 |
| 精确匹配 | 960 |
| 反例 | 0 |

完整逐档记录与各自 `raw_eltdx.json` SHA-256 见 [`20261126_eltdx_price_delta_raw_audit.csv`](../research/20261126_eltdx_price_delta_raw_audit.csv)，证据文件 SHA-256：`0d21c30c9267fa66ad8377c619aea85e3d1ede43b1e573ee1a1936dc3e9ec27e`。

数据日期只用于划定保留样本范围；公式比较发生在同一行情记录内，不依赖目录日期推断价格或字段日期。
