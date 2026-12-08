# KPL amplitude 历史身份退役（2026-12-09）

## 裁决

仅退役旧 registry 身份 `开盘啦(kpl)::amplitude`：`status=disproved`、`status_resolution=retired_legacy_path`，不保留 `canonical` 或单位，不建立别名、字段映射或跨源关系。此裁决不否定振幅语义，也不改变任何精确 KPL 字段。

## 证据

1. [`source_lineage.json`](../source_lineage.json) 将历史标签 `开盘啦(kpl)` 映射到复合运行时容器 `market_sources`，明确说明它不是开盘啦专用 API 身份；专用涨停明细身份为 `开盘啦(kpl_limit_up_detail)`，运行时别名是 `kpl`。
2. [`20261118_kpl_source_identity_correction.md`](20261118_kpl_source_identity_correction.md) 已撤回把 `DailyLimitPerformance` 证据登记到旧标签的裁决：数据实际来自 `开盘啦(kpl_limit_up_detail)::amplitude`。该精确字段保持已验证；证据不转移到 `开盘啦(kpl)::amplitude`。
3. KPL 还有另一条同名但独立的精确身份 `开盘啦(kpl_w8)::amplitude`，其 lineage 标为研究路径、非日常采集运行源，且仍未验证。两个精确身份都不能仅凭同名确定为旧裸身份的唯一承接路径。
4. [`20261209_kpl_amplitude_alias_path_audit.csv`](../research/20261209_kpl_amplitude_alias_path_audit.csv) 对保留期内 32 份 `raw_market_sources.json` 完整对象树逐层查找精确键 `amplitude`：32/32 未发现。32 份目录的 `meta.data_date` 均与目录日期相同；14 份采集时段为 `closed`，其中 12 份来源状态为 `ok`，另 2 份为 `partial`。后两份不作为完整收盘样本依据；12 份 `closed/ok` 完整样本也均无该键。表中保留 raw 与 meta 的 SHA-256，便于复核。
5. 当前 [`capture_catalog.py`](../../../scripts/capture_catalog.py) 和 [`capture_field_probe.py`](../../../scripts/capture_field_probe.py) 将 `market_sources` 作为复合容器记录；[`stock_common/sc_kpl.py`](../../../stock_common/sc_kpl.py) 仅在独立的 `get_kpl_limit_up_detail()` 中把 `DailyLimitPerformance row[17]` 输出为 `amplitude`。因此不能把该代码路径当作旧复合容器身份的证明。

## 保留范围

- `开盘啦(kpl_limit_up_detail)::amplitude` 继续保留原有语义、单位、样本与 verified 状态。
- `开盘啦(kpl_w8)::amplitude` 继续保持其独立状态，不因本裁决升级或降级。
- 原始采集、2026-11-18 定案及来源归属撤回记录均保留；本裁决只表示旧的未限定来源身份不再作为待破解字段。
- 不将采集时段或目录日期当作振幅语义证据，也不把同名路径视为字段等价。
