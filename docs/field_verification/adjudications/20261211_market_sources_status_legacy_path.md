# `market_sources::status` 裸路径身份裁决

日期：2026-12-11。裁决范围仅为精确身份 `市场源(market_sources)::status`。

保留期内完整 raw 树没有独立根路径 `status`。实际同名键分属上游响应 `cls_market_emotion.up_down_dis.status` 与项目探测元数据 `__source_meta__.levistock_daily_candidate.status`。因此裸身份存在歧义，不能指定一个唯一 canonical；将旧身份记为 `disproved / retired_legacy_path`，并保存裁决前状态快照。

将响应中实际存在的 `市场源(market_sources)::cls_market_emotion.up_down_dis.status` 单独登记为 `unverified / runtime_path_unregistered`。30 个合格采集批次中该值都是布尔 `true`，但公开接口说明未定义此子键，不能据此定案。它继续保留在未知字段队列，并以恒值理由暂缓重复猜测。新路径不继承旧身份释义，不创建映射，也不确认来源实际数据日。

完整样本范围、接口路径、合格条件、代码链与来源日期限制见[第 149 轮研究报告](../research/20261211_market_sources_status_round149.md)。逐批 raw/meta SHA-256 见[审计清单](../research/20261211_market_sources_status_manifest_round149.csv)，命中路径与样本筛选摘要见[结构审计](../research/20261211_market_sources_status_audit_round149.json)。
