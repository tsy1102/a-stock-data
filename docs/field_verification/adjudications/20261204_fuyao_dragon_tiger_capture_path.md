# Fuyao 龙虎榜采集容器路径裁决（2026-12-04）

## 决定

将精确身份 `同花顺-fuyao::dragon_tiger` 从未知字段队列移出，状态为 `disproved / collector_output_container`。它是项目输出容器 `market.dragon_tiger`，不是上游独立业务字段。此决定不排除容器下的任何叶字段。

## 代码与路径证据

- [`capture_catalog.py`](../../../scripts/capture_catalog.py) 将 `fuyao.dragon_tiger` 接口单元输出路径精确登记为 `market.dragon_tiger`。
- [`capture_verified_collectors.py`](../../../scripts/capture_verified_collectors.py) 调用 Fuyao 适配器，将官方响应 `data` 对象写入 `out["market"]["dragon_tiger"]`。
- [`sc_fuyao.py`](../../../stock_common/sc_fuyao.py) 将上游 `stock_items[]` 和 `hot_money_items[]` 保留为数据记录；官方契约没有名为 `dragon_tiger` 的响应字段。
- [`audit_field_completeness.py`](../../../scripts/audit_field_completeness.py) 对非空对象/记录列表递归提取叶字段。本次把 `dragon_tiger` 与 `hot_list_hour` 登记为 Fuyao 输出容器 token，防止历史空容器被误提取成字段；容器内叶路径仍由审计递归提取。
- 2026-12-04 成功补采的 `raw_fuyao.json` 与同目录 `meta.json` 的哈希、接口回显日期及记录数量见[当日 Fuyao 契约研究](../research/20261204_fuyao_dragon_tiger_capture_fix.md)。单元状态为 `ok`；真实上游字段键均位于容器内。缺失 `hot_money_items` 内容只是该日期没有游资榜记录的空列表，不构成字段缺失结论。

该路径仅作为输出容器身份保留审计记录。龙虎榜记录字段的语义仍依据精确接口官方契约分别核验；来源日期只对同一龙虎榜响应的记录数组生效，不传播给 Fuyao 其他接口。
