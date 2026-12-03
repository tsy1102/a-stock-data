# stock_common 公共业务层

stock_common/ 为报告和 core/ 提供网络请求、来源适配、字段规范、分析组件和报告共用功能。公共导出以 stock_common/__init__.py 为准。

| 模块 | 职责 |
|:---|:---|
| sc_network.py | HTTP 请求、限流和传输保护 |
| sc_datasource/ | 分来源的数据适配器，见[子包索引](sc_datasource/README.md) |
| sc_schema.py | 字段和数据结构约定 |
| sc_report_runner.py、md_render.py | 报告运行及 Markdown 输出 |
| sc_technical.py、sc_risk.py、sc_scoring.py | 技术指标、风险和评分 |
| stock_calendar.py | 交易日判断 |
| sc_kpl.py、sc_plate_rot.py | KPL 与板块轮动适配 |
| sc_fault_tolerance.py | 通用容错组件 |

具体来源、字段身份与请求策略分别以适配器、[字段注册表](../docs/field_verification/field_registry.json)和网络层规则为准。本文件仅说明模块职责。