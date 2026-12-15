# 报告数据与来源

五类报告均由 `main.py` 调度 `get_*_research_report.py`。`--research` 保留为兼容参数，默认行为相同。
报告数据按用途通过公开适配器取得，字段身份以[主注册表](field_verification/field_registry.json)为准。
历史字段路由已随旧版脚本退役，历史报告只用于追溯。

| 报告 | 数据契约 |
|---|---|
| 短线、中线、长线 | [个股报告](individual_research_reports.md)和[个股取数](../core/research_report_data.py) |
| 全市场策略、市场观察 | [策略与市场报告](market_research_reports.md)和[市场取数](../core/market_research_data.py) |

报告共用[渲染与运行框架](../stock_common/sc_research_report.py)。日期、单位、来源和降级规则以对应取数代码及测试为准。
接口字段的语义证据见[字段验证索引](field_verification/README.md)，接口血缘见[来源索引](source_repository_map.md)。
