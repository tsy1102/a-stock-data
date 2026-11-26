# 2026-11-26 KPL 精选板块 `institution_add` 来源内语义裁决

## 裁决范围

仅裁决注册表 `市场源(market_sources)` 中两个由同一条 KPL 精选板块响应产生的精确路径：

- `institution_add` → `kpl_plate_strength.[*].institution_add`
- `col_14` → `kpl_plate_strength.[*].raw_columns.col_14`

两者在本接口中是归一化值与原始列的同记录别名。不扩展到 `开盘啦(kpl)::institutionIncrease`、其他 KPL 子接口或 KPH，不创建跨来源 `mappings`，也不把 `market_sources` 的其他字段归为 KPL。

## 语义证据

开盘啦官网的[产品说明](public_web/20261126_kpl_institution_add.md)以板块为单位比较不同季度的机构增仓和减仓金额，并列出一季报、中报、三季报、年报数据的预计覆盖时间。它支持字段角色为**精选板块的季度机构持仓增减金额**：正值表示增仓，负值表示减仓。该解释不表示机构持有股数、日内主力净流入，也不确认具体机构范围或算法。

官网文章不是 API 字段表。另一个公开客户端研究仓库记录了与项目相同的 `RealRankingInfo` / `ZhiShuRanking` / `ZSType=7` 精选板块接口，并将响应位置 `[14]` 标为“机构增仓”；该资料仅作接口位置的次级线索，不当作官方契约。项目自己的适配器 [`get_kpl_plate_strength`](../../../stock_common/sc_kpl.py) 将 `row[14]` 写入 `institution_add`，并从同一行生成 `raw_columns.col_14`；保留 raw 还保存了原始 `__raw_row__`。

## 保留样本与日期边界

按 [`capture_retention.py`](../../../scripts/capture_retention.py) 的保留边界读取 24 个同时具有 `raw_market_sources.json` 和 `meta.json` 的日期目录。2026-10-15 目录没有板块行；其余 23 个采集批次各有 20 行，共 460 行、126 个板块代码。逐行复算结果：

| 核对 | 比较数 | 相等 | 缺失 | 不一致 |
| --- | ---: | ---: | ---: | ---: |
| `institution_add` 与同条 `raw_columns.col_14` | 460 | 460 | 0 | 0 |
| `institution_add` 与同条 `__raw_row__[14]` | 460 | 460 | 0 | 0 |

样本包含 271 个正值、98 个负值、91 个零值和 222 个不同数值。56 个板块代码在不同**归档采集批次**中出现不同值；这只说明留存快照非恒定，不把文件夹名或运行时间当作来源业务日期，也不把快照数当作独立行情日。

**来源日期未登记。** `raw_market_sources.__source_meta__` 没有 `kpl_plate_strength` 的端点级 `as_of_date` 或报告期。`meta.source_as_of_dates.kpl` 描述独立的 `kpl.limit_up_detail` 采集器，不能继承给 `market_sources.kpl_plate_strength`。因此不为这些值填写行情来源日或季度报告期，也不以这些批次进行正式跨源碰撞。CSV 中的运行日、目录目标日和盘面阶段只用于定位采集批次。

逐行值、精确采集批次和对应 raw/meta SHA-256 见[审计 CSV](../research/20261126_kpl_institution_add_audit.csv)与[哈希清单](../research/20261126_kpl_institution_add_manifest.csv)。所有样本都从保留期目录按原始 JSON 复算，没有使用边界前样本。

## 登记内容与未决属性

- 登记语义为**开盘啦精选板块按季度报告更新的机构持仓增减金额**；正值为增仓、负值为减仓。
- 原始单位留空。官网展示的“亿元”示例不是本项目同板块、同报告期的原始值核对，不能据此换算原始单位。
- 精确报告期标签、机构主体范围、板块归属/汇总算法、刷新回填时点均未从该接口响应中确认。季度更新规律只说明频率，不足以把任何采集运行日赋给一个报告期。
- 只确认 `market_sources::institution_add` 与 `market_sources::col_14` 这两个 KPL 子树身份；不推断相同命名的其他来源字段等价。
