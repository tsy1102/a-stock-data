# ELTDX realtime_rank 原始字段来源契约裁决

## 裁决

依据项目固定的 ELTDX v3.3.2 Helper/模型输出契约，定案 `TDX-eltdx(适配层)` 的五个精确字段路径：

| 字段 | 来源内含义 | 单位 | 保留的未知项 |
|:--|:--|:--|:--|
| `active1` | 分类行情记录中的活跃序号，原样保留 | 协议原始整数 | 取值规则和业务作用未公开 |
| `active2` | 分类行情记录中的状态序号，原样保留 | 协议原始整数 | 取值规则和状态代码表未公开 |
| `server_time_raw` | 分类行情记录的服务器行情时间原始值 | 未公开 | 编码、时区和日期口径 |
| `amount_raw` | 成交额 compact-float 原始编码，与解析后的 `amount` 分列 | 未公开 | compact-float 解码公式及金额单位 |
| `open_amount_raw` | 开盘金额原始值，与 `open_amount` 分列 | 未公开 | 转换公式和金额单位 |

结构化决定见 [`20261126_eltdx_realtime_rank_raw_contract.json`](20261126_eltdx_realtime_rank_raw_contract.json)。裁决只确认 ELTDX 适配层输出字段的来源内角色，不声称这些是通达信原生线协议定义，不建立跨来源映射。`server_time_raw` 不作为来源日期锚；不得据此推断 `as_of_date`。

## 路径与证据

项目固定 `requirements.txt` 中的 `eltdx==3.3.2`。该版本的 `7709-分类行情` 文档说明 `client.helpers.realtime_rank()` 基于原生 `0x054b` 分类行情，并逐项解释 `CategoryQuoteRecord` 的五个字段。Helper 的 `RealtimeRankRow.raw` 保留原始 `CategoryQuoteRecord`；项目 `collect_eltdx` 调用该 Helper，再通过 dataclass 序列化写入：

```text
client.helpers.realtime_rank().rows[*].raw.<field>
  -> raw_eltdx.json.global_helpers.realtime_rank.rows[*].raw.<field>
```

对 `MIN_CAPTURE_DATE=2026-10-15` 之后、存在 `raw_eltdx.json` 的 24 个归档日进行了结构核验。每个归档日有 80 条榜单记录，五字段各自在 1,920/1,920 条记录中非空。逐日原始文件 SHA-256、字段覆盖数和示例值保存在 [`20261126_eltdx_realtime_rank_raw_contract_audit.csv`](../research/20261126_eltdx_realtime_rank_raw_contract_audit.csv)，该 CSV 的规范 LF SHA-256 为 `6702065234f94ea9fe721474a06293ecc4899227cbfb4c325004cfc3dcd2bbdf`。

归档样本仅核实项目保存路径和字段存在性；字段语义来自固定版本的 Helper/模型契约。目录日期及运行时间不用于证明这些榜单记录的实际行情日。

## 后续边界

- `active1`、`active2` 的原始数值虽在样本中变化，但契约没有公开枚举/业务规则；本次不按数值猜测。
- `server_time_raw` 的样本数值不足以证明编码或时区，不转换为日期锚。
- `amount_raw` 与 `open_amount_raw` 均保留原始口径；未核实解码函数前不推导单位或金额公式。
- 其他接口的同名字段保持各自完整来源路径和既有裁决，不因本次同名而合并。
