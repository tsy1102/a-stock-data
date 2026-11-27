# ELTDX 实时排行 `name` 字段定案（2026-11-27）

## 裁决

`TDX-eltdx(适配层)::name` 是实时排行行对应证券的名称。ELTDX `RealtimeRank` Helper 按同一行的 `full_code` 从证券代码表补入名称；项目归档路径为 `global_helpers.realtime_rank.rows[].name`。字段单位不适用，注册表单位留空。

该裁决确认的是固定 ELTDX 适配层返回模型，不表示通达信 `0x054b` 原始行情响应包含 `name` 字段。Helper 文档明确说明它在 `list_by_category()` 行情数据之上执行代码表名称补全和排名整理；固定实现通过 `security_map.get(full_code).name` 填入 `RealtimeRankRow.name`。参见上游固定版本[实时榜单文档](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/docs/helpers/%E5%AE%9E%E6%97%B6%E6%A6%9C%E5%8D%95.md)及[Helper 实现](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/src/eltdx/helpers/core.py)。固定 revision 为 ELTDX v3.3.2，commit `646c7a5d53cae3c243a1d6b705188fe9880a3e03`。

## 项目路径与样本

项目 `scripts/capture_tcp_collectors.py::collect_eltdx()` 调用 `client.helpers.realtime_rank()`；`_jfy()` 对 dataclass 递归执行 `asdict()`，因此 `RealtimeRankRow.name` 保留在 `global_helpers.realtime_rank.rows[].name`，不会提升为行情协议根字段。项目来源名、行结构及 JSON 归档路径与此上游契约相符。

按 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的保留边界，仅检查 2026-10-15 起且同时具有 raw 与 meta 的批次。严格筛选 ELTDX 状态为 `ok`、`n_expected` 为正整数且 `n_received == n_expected` 后，得到 24 个完整批次；每批 80 条排行记录，共 1,920 条。名称键在 1,920/1,920 条中存在，值均为非空字符串。2026-10-19 虽标记 `ok`，但元数据缺少有效 `n_expected` / `n_received`，因此未纳入样本。逐批 raw/meta SHA-256 与覆盖计数见[机器可读审计](../research/20261127_eltdx_realtime_rank_name_audit.json)。

这些归档用于验证项目实际保存的路径与字段存在性；目录日期不作为来源实际行情日证据，也不据此做跨源碰撞。

## 注册表变更

使用来源契约裁决将上述 ELTDX 来源字段更新为 `verified`，并在释义中保留 Helper 补名及精确归档路径。其他来源的 `name` 字段保持独立；不新增 `mappings`，不更改采集代码或来源路由。
