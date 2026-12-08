# 未知字段轮动第 104 轮：定案巨潮公告类型名称

复核日期：2026-12-08。本轮只读取项目代码、注册表、字段参考文档和已留存的巨潮官方公告响应样本；没有运行采集、补采、健康探测或行情接口请求。

## 目标与证据

目标是未被暂缓的精确路径 `巨潮(cninfo)::type`。当前状态因历史聚合范围不清而为 `unverified / aggregate_status_scope_unresolved`，元数据为空。

当前适配器 `stock_common/sc_datasource/_holders.py::get_strategic_announcements()` 对巨潮官方 `POST /new/hisAnnouncement/query` 响应执行明确映射：`announcements[*].announcementTypeName` → `type`；上游值为 null 或缺失时输出空字符串。接口无公告时的 TDX F10 回退记录不含类型键，因此也会输出空字符串；这只限制空值的来源判断，不改变 `type` 的非空语义。

2026-11-24 留存的巨潮官方响应样本包含 30 条记录：`announcementTypeName` 为 null 的记录 30/30；`announcementType` 为非空编码的记录 30/30。样本文件 SHA-256：`AC49ECCFC30EF698B2986A031FF1A470E3CB1076A3A22979D424207E0C8C57A2`。官方键名、当前代码的直接映射和逐行响应结构共同支持将该字段定义为“公告类型名称”。空样本不支持解读 `announcementType` 编码或空值原因，本轮不做这些推断。

## 裁决

通过单源上游契约核验，将 `巨潮(cninfo)::type` 登记为 `announcement_type_name`，释义“巨潮公告类型名称字段，对应官方公告响应 `announcements[].announcementTypeName`；上游为 null 时项目输出空字符串；不代表 `announcementType` 编码字段”，单位留空。此结论只适用于该精确来源路径，不影响东方财富、同花顺、新浪等其他来源的同名 `type`。

本轮没有创建跨源映射，没有修改采集逻辑，也没有将市场时段数据加入碰撞。裁决文件见[审计说明](../adjudications/20261208_cninfo_announcement_type_source_contract.md)与[机器可读记录](../adjudications/20261208_cninfo_announcement_type_source_contract.json)。

## 本轮结果

- 日常未知字段：357 → **356**。
- 注册表逐源 `unverified`：477 → **476**；已有 4 条状态冲突不变。
- 新定案字段：1 个精确来源路径；不推断响应中的类型编码或空值成因。
- 版本：17.8.81 → **17.8.82**。
- 完整离线验收：`scripts/run_offline_checks.ps1` 全部通过；测试 1,858 passed、1 skipped、52 deselected，12 个子测试通过。
