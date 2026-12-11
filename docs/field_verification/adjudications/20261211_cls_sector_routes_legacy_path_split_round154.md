# 财联社板块路径拆分与旧身份退役（第 154 轮）

日期：2026-12-11。范围仅为 `财联社(cls)` 中的九个未限定叶路径，不影响其他来源的同名字段。

复核证实旧注册表把 `market_wind_cls`、`get_sector_heat` 和 `get_sector_rotation` 的字段压在同一组无路由前缀身份下。`plate_code` / `plate_name` 分别出现于三个接口，不能继续共用旧身份；其余旧叶名也统一迁移到完整接口路径。十二个有足够上游证据的完整路径由独立来源契约裁决登记；`get_sector_heat[].rank_change` 与 `get_sector_heat[].is_new` 只登记为未验证路径。

本决定只退役九个无接口限定的旧身份，不否定新路径，也不创建跨来源映射。`plate_code`、`plate_name` 因拆分后有多个接口路径不指定唯一 canonical；其余旧身份在 `canonical` 指向唯一新路径。裁决前完整快照保存在 `field_registry.json` 的 `superseded_status_evidence`。

证据见[第 154 轮研究报告](../research/20261211_cls_sector_routes_round154.md)、[路径审计 JSON](../research/20261211_cls_sector_routes_audit_round154.json)、[候选批次清单](../research/20261211_cls_sector_routes_manifest_round154.csv)、[热度样本](../research/20261211_cls_sector_heat_samples_round154.csv)、[轮动样本](../research/20261211_cls_sector_rotation_samples_round154.csv)及[官方端点响应](../research/20261211_cls_official_endpoint_observations_round154.json)。
