# ELTDX 未限定路径与实时榜单尾部字段核验（2026-11-28）

## 裁决摘要

- 将 TDX-eltdx(适配层)::kline_day 与 ::rows 认定为采集输出容器，不是上游业务叶字段。分别保留 K 线记录、榜单行及其子字段的注册状态。
- 将 ::time_raw、::unknown_after_time_raw、::unknown_after_outer_raw、::tail_raw 四个未限定旧身份从破解队列移除。前三项仅对应已验证的 quote_snapshot 完整路径；裸 tail_raw 同时对应快照与分类行情原始记录，故不指定单一 canonical。
- 新增并按固定 ELTDX v3.3.2 来源契约核验 realtime_rank.rows[].raw.tail_raw：这是 CategoryQuoteRecord 的扩展原始字段。上游未定义其业务内容或解码方式，故不臆测。
- 不改变采集逻辑、来源路由、日期策略或跨源 mappings；不使用缺少 as_of_date 的 ELTDX 样本进行数值碰撞或日期继承。

## 留存样本与资格

依 scripts/capture_retention.py 的 2026-10-15 保留边界扫描 26 个同时具有 raw_eltdx.json 与 meta.json 的日期目录。25 个批次同时满足目录名等于 meta.data_date、来源状态为 ok、n_expected=n_received=20 且 n_error=0，纳入结构核验；2026-10-19 因来源元数据缺少完整接收计数而排除。审计没有读取保留边界前的样本。

逐目录 raw/meta SHA-256、字段精确上下文、JSON 类型和容器长度见 [路径审计 CSV](../research/20261128_eltdx_legacy_path_audit.csv)。CSV 规范 LF SHA-256：9e78ac0b45f2e6a18d618c6fdaea94bb31e13eb8cf8e985a3575dd40f2c5ea04。

## 容器身份

项目 scripts/capture_tcp_collectors.py::collect_eltdx 将日 K 序列序列化为 stocks.<code>.kline_day 列表；25 个合格批次共 500 个股票记录均将其保存为 list。完整性审计 scripts/audit_field_completeness.py::_eltdx_capture_paths 递归进入该容器并登记 KlineBar 子字段。固定版 [ELTDX K 线契约](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/src/eltdx/docs/methods/7709-K%E7%BA%BF%E5%91%A8%E6%9C%9F%E7%BA%BF.md)将 KlineSeries.bars 定义为 K 线列表。故 kline_day 是项目采集容器，不能作为单一业务字段释义；容器内 kline_day[].<field> 不受此裁决影响。

裸 rows 在保留样本中对应以下列表容器：global_helpers.limit_ladder.rows（25 批）、global_helpers.theme_strength_rank.rows（25 批）、global_helpers.realtime_rank.rows（25 批）和历史别名 global_helpers.stock_theme_strength_rank.rows（18 批）。当前 collect_eltdx 调用 theme_strength_rank，不再单独调用 stock_theme_strength_rank；历史别名仅说明归档结构。完整性审计提取列表内字段，不将 rows 本身当作业务叶字段。空列表仍是已观察到的容器，不据此判定接口失败。

采集输出容器规约原先仅覆盖 CAPTURE_UNIT_CATALOG 登记的组合采集器，本次补充了未登记的直接采集器情形：须有采集赋值、递归字段提取和合格 raw/meta 哈希清单共同证明。该规约变更不扩展容器下子字段的排除范围。

## 裸字段路径拆分

在 25 个合格批次、500 条股票记录中：

- time_raw、unknown_after_time_raw、unknown_after_outer_raw 各 500/500 出现在 stocks.<code>.quote_snapshot.<field>，值类型均为整数；这些完整路径已经分别登记，不把裸名当成另一个当前来源字段。
- tail_raw 共 2,500 条，均为字符串：500 条位于 stocks.<code>.quote_snapshot.tail_raw，2,000 条位于 global_helpers.realtime_rank.rows[].raw.tail_raw。两种对象及接口上下文不同，裸 tail_raw 不可唯一指向一个字段。
- 裸字段身份被退出时保留原 reference_evidence 与前状态快照。quote_snapshot 下的已验证路径不改动。

## realtime_rank.rows[].raw.tail_raw 来源契约

固定版本 [ELTDX 7709 分类行情文档](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/src/eltdx/docs/methods/7709-%E5%88%86%E7%B1%BB%E8%A1%8C%E6%83%85.md)在 CategoryQuoteRecord 字段表中将 tail_raw 列为扩展原始字段。项目采集器调用 client.helpers.realtime_rank()，该返回表中的 rows[*].raw 是 CategoryQuoteRecord；_jfy 递归序列化至 raw_eltdx.global_helpers.realtime_rank.rows[].raw.tail_raw。25 个合格批次共 2,000 行均存在此精确路径。

本裁决只确认适配层字段身份和“扩展原始字段”角色。原始片段的协议编码含义、日期语义和单位均未定义；未据名称、邻接字段或跨源数值推断。

## 注册表变化

| 精确旧身份 | 处理 | 保留的精确路径 |
|:---|:---|:---|
| TDX-eltdx(适配层)::kline_day | disproved / collector_output_container | stocks.<code>.kline_day |
| TDX-eltdx(适配层)::rows | disproved / collector_output_container | 上述四个 global_helpers.*.rows 容器 |
| TDX-eltdx(适配层)::time_raw | disproved / retired_legacy_path | quote_snapshot.time_raw |
| TDX-eltdx(适配层)::unknown_after_time_raw | disproved / retired_legacy_path | quote_snapshot.unknown_after_time_raw |
| TDX-eltdx(适配层)::unknown_after_outer_raw | disproved / retired_legacy_path | quote_snapshot.unknown_after_outer_raw |
| TDX-eltdx(适配层)::tail_raw | disproved / retired_legacy_path | quote_snapshot.tail_raw；realtime_rank.rows[].raw.tail_raw |

新增 realtime_rank.rows[].raw.tail_raw 作为已验证的来源契约字段。没有修改以上完整子路径的既有语义，也没有建立跨源映射。路径与来源日期审计使用结构证据，不能用于行情日期推断。
