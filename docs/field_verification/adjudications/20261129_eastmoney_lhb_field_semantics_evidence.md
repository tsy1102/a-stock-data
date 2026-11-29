# 东方财富龙虎榜字段来源内实证（2026-11-29）

## 范围与路径

- 精确身份：`市场源(market_sources)::dragon_tiger_today[].<FIELD>`；只限 `market_sources` 采集器的 `dragon_tiger_today` 子接口，不把整个混合 `market_sources` 来源族认定为 Eastmoney，也不创建跨源映射。
- 采集路径：`scripts/capture_field_probe.py` 在 `include_context` 下调用 `eastmoney_datacenter("", "RPT_DAILYBILLBOARD_DETAILSNEW", filter_str=..., page_size=50, sort_columns="TRADE_DATE", sort_types="-1")`；原始响应记录直接保留于 `raw_market_sources.json`。适配器定义见 `stock_common/sc_datasource/_eastmoney.py::eastmoney_datacenter`，端点为 `https://datacenter-web.eastmoney.com/api/data/v1/get`。
- 采集单元证据：`meta.json` 记录目标数据日 `2026-11-27`、采集自然日 `2026-11-29` 06:09:32（北京时间）、收盘阶段、单元状态 `ok`、50 行、0 error、0 skip；wire request 数未监测，故不推断实际 HTTP 请求数。采集时目录根 `trade_date` 是项目请求日期，行级 `TRADE_DATE` 才是来源事件日期。
- raw SHA-256: `e46aa0b81cc6337c2c5e56cde8efe884eaa84d47387909ff5404cb7387b1ba13`；meta SHA-256: `0e864d791e8bb578ce7e55d2e533f81420c56eb46aed2b428bd3ef08831ac2f3`。保留期路径扫描清单：[逐目录 LHB 路径审计](../research/20261129_market_sources_lhb_path_inventory.csv)，50 行字段与公式清单：[样本审计](../research/20261129_eastmoney_lhb_sample_audit.csv)，网页逐项显示值：[官网观测](../research/20261129_eastmoney_lhb_public_page_observations.csv)。

## 官方公开定义与独立佐证

- 东方财富[每日龙虎榜详情](https://data.eastmoney.com/Stock/tradedetail.html) 在本次核查时显示数据日期 `2026-11-27`；表格列名包括代码、名称、解读、收盘价、涨跌幅、龙虎榜净买额/买入额/卖出额/成交额（万元）、市场总成交额（万元）、净买额占总成交比、成交额占总成交比、换手率、流通市值（亿元）及上榜原因。页面提供方标注东方财富 Choice 数据。
- 独立第三方实现 [Micro-sheep/efinance `config.py`](https://github.com/Micro-sheep/efinance/blob/main/efinance/stock/config.py) 将同一组接口键逐项映射到上述中文列名。它只作次级佐证；最终释义以项目精确采集路径和东方财富公开列名、样本对照为依据，不采纳其未验证单位或隐藏规则。
- 官网页面中三条 2026-11-27 记录（001358 兴欣新材、600103 青山纸业、113678 中贝转债）已与项目同日 raw 对照；数值列按官网可见精度比较，原值换算和逐字段结果见网页观测 CSV。流通市值原值除以 `100,000,000` 显示为亿元；各类金额原值除以 `10,000` 显示为万元；涨跌幅、比例和换手率按百分数显示。此证据只确认公开列义/原始单位，不确认未公开的字段代码表。

## 50 行响应关系审计

- 50 行、46 个不同证券代码；50/50 的 `TRADE_DATE` 均为 `2026-11-27 00:00:00`，与页面数据日一致。逐行数据页字段显示值与 raw 在各自页面精度下吻合。
- `BILLBOARD_NET_AMT = BILLBOARD_BUY_AMT - BILLBOARD_SELL_AMT`：50/50，最大浮点残差 `2E-7` 元；`DEAL_NET_RATIO = BILLBOARD_NET_AMT / ACCUM_AMOUNT × 100`：50/50；`DEAL_AMOUNT_RATIO = BILLBOARD_DEAL_AMT / ACCUM_AMOUNT × 100`：50/50。
- 同响应别名：`SUM_BUY_AMT = BILLBOARD_BUY_AMT` 50/50；`SUM_SELL_AMT = BILLBOARD_SELL_AMT` 50/50；`NET_BS_AMT = BILLBOARD_NET_AMT` 50/50。只记录来源内重复/别名，不登记跨源映射。
- `SECUCODE` 与 `SECURITY_CODE + "." + MARKET` 一致 50/50。`SECURITY_INNER_CODE` 在 46 个证券代码上保持单值映射，未出现一个内部码对应多个证券代码；`TRADE_ID` 在 50 条上榜记录中均唯一。
- `TRADE_MARKET_CODE` 在本批 7 个观测编码与 `TRADE_MARKET` 标签一一对应；`MARKET` 仅见 SH/SZ/BJ，表达交易所简称。`SECURITY_TYPE_CODE` 仅观察到 058001001（45 条股票记录）和 060（5 条可转债记录），只确认证券分类代码角色，不声称完整官方代码表。
- `CHANGE_TYPE` 有 11 个代码与 18 种 `EXPLANATION` 条件文字并列；代码 137012 对应多种按证券类型/市场区分的文字条件。因此只确认其为上榜条件类别编码，不发布逐码完整释义。
- `BILLBOARD_DEAL_AMT = BILLBOARD_BUY_AMT + BILLBOARD_SELL_AMT` 仅 49/50。唯一异常为 301391 卡莱特：买入额、卖出额、成交额和市场成交额均为 6,418,943,177.68，净额为 0；不把这条记录计入公式关系证据或网页值样本，也不将其作为字段标签反例。保留为接口数据质量异常。
- `BUY_RATIO`/`SELL_RATIO` 与当前可验证总成交额口径不一致，未找到足以确定分子、分母的契约；席位字段虽非恒值，但位编码含义未知；`D1/D2/D5/D10/D20/D30_CLOSE_ADJCHRATE` 本次 50/50 全为 null。以上十条路径继续保持未验证；空值只表示当前接口样本无信息，不推断字段无用。

## 裁决边界

- 直接标签字段、字段单位和同响应别名按精确路径登记；代码型字段仅确认类别角色或已观察到的映射范围。未观测值的完整枚举、构成公式、来源更新节奏和跨日未来表现字段继续未知。
- 不为 `market_sources` 整体确认 Eastmoney 来源族；只确认 `market_sources.dragon_tiger_today` 这个采集单元的实际 Eastmoney Data Center 接口身份。不开启额外采集，不把目录日期、请求日期扩展为其他字段业务日期。
