# Eastmoney em_hot hot_rank 容器路径裁决（2026-12-09）

## 裁决

将精确身份 东财-热榜(em_hot)::hot_rank 标为 disproved / collector_output_container。该结论只表示采集输出中的顶层 hot_rank 是列表容器，不是待破解的上游叶字段；不表示接口失败，也不改变列表项字段的状态。

## 证据

- source_lineage.json 将 em_hot 标为 Eastmoney 的独立来源别名。
- capture_catalog.py 将 em_hot 的输出路径登记为 hot_rank。
- capture_http_collectors.py 的 collect_em_hot() 返回 hot_rank: em_hot_rank(top=50)。stock_common/sc_datasource/_quotes.py 中 em_hot_rank() 的返回类型是 List[Dict[str, Any]]，说明该路径承载的是记录列表。
- audit_field_completeness.py 从 raw_em_hot.json 的 hot_rank 列表逐项读取字典键；它登记列表记录内的键，不把 hot_rank 根列表作为字段。
- 保留期内 2026-12-02 归档与来源成功状态、目录日、meta.data_date、采集日及收盘阶段一致，可用于结构核对；该批列表为空，只支持确认输出形状，不支持字段值或来源日期结论。2026-12-04 归档的 meta.capture_date / run_date 为 2026-12-07 且总采集阶段为 pre_open，与该批 source_capture_started_at 及目录日不一致，排除其 raw 结构证据。逐目录状态及 raw/meta SHA-256 见[结构审计清单](../research/20261209_em_hot_hot_rank_container_audit.csv)。
- 工作流允许依据精确采集路径、序列化结构、完整性审计和合格归档区分输出容器与上游叶字段；空列表不证明接口失败或字段不存在。详见[容器路径规约](../ADJUDICATION_WORKFLOW.md#排除采集器输出容器路径)。

## 范围

本裁决只排除 Eastmoney 的顶层列表容器路径。列表项中的 rank、code、name、price、pct、rank_chg 等字段仍按各自完整路径和当前注册状态独立处理；不批量解释或删除任何叶字段。Fuyao 的同名路径 同花顺-fuyao::hot_rank 仍按其官方契约维持独立状态，本裁决不建立跨源映射，也不合并两个公司的来源。

本轮只查阅本地代码和留存文件；没有采集、补采、健康探测、缓存刷新或实时接口请求。
