# 新版个股研究报告

从仓库根目录执行。可将 `--all` 换为 `--sht`、`--med` 或 `--lng`，只生成需要的报告。

```powershell
.\scripts\run_with_system_python.ps1 main.py --all 600519 --no-upload
```

新版报告文件名包含 `sht_research`、`med_research` 或 `lng_research`。移除 `--no-upload` 可按既有方式同步到 Google Drive。直接入口为 [短线](../get_sht_research_report.py)、[中线](../get_med_research_report.py)和[长线](../get_lng_research_report.py)。

## 三份报告回答的问题

| 报告 | 优先阅读 | 主要证据 |
|---|---|---|
| 短线复盘 | 收盘结构、成交额相对基准、连板封单和当日异动 | 通达信日 K、日期合格的 ZHB 统计、Fuyao 异动快照、近期公告 |
| 中线业绩跟踪 | 年内累计收入和归母利润同比、同期间经营现金流、业绩和经营事件 | 期末与来源标注日均有效的利润表和现金流量表、45 日内关键词公告 |
| 长线企业质量 | 最近五个已结束财年的盈利覆盖、资本开支后现金、负债和分红 | 年度利润表、现金流量表、资产负债表、除权除息事件、180 日内关键词公告 |

## 字段与日期边界

| 证据 | 消费的注册表字段或来源路径 | 资格判定 |
|---|---|---|
| 通达信日 K | `TDX-eltdx(适配层)` 的 `open`、`high`、`low`、`close` 及日 K 适配器成交额 | 目标日取北京时间最近已收盘交易日。开盘和收盘变化用紧邻交易日收盘价。价量缺口和冲突的日 K 不纳入计算。价格未复权，跨除权除息日的价格差不等于投资收益。成交额相对值要求前 20 个交易日均有正成交额。 |
| ZHB | `ZHB-tdxstat::[33]`、`ZHB-tdxstat2::[4]` | 文件数据日与目标收盘日一致。行内日期出现时也必须一致。封单金额以万元原单位展示并保留正负。 |
| Fuyao 异动 | `thscode`、`tag_name`、`analysis_content`。批次 `data.timestamp` 确认快照时点 | 仅查询当日端点，按股票代码验证记录。快照须与目标数据日同日且时间不早于收盘。日期有效的空快照单独展示。 |
| Fuyao 财报 | `currency`、`period`、`period_end_ms`、`report_date_ms`。利润表使用 `operating_income`、`parent_holder_net_profit`、`basic_eps`。现金流量表使用 `act_cash_flow_net`、`pay_fixed_assets_etc_cash`。资产负债表使用 `assets_total`、`total_debt`、`cash` | 核对标的、人民币、报表类型、报告期与来源标注日。标注日可能对应后续披露或重述，无法据此确定原始披露日。报表缺失时按整张表降级到新浪合并财报。 |
| 新浪财报 | `新浪(扩展API)::item_value`，限定报表类别、科目代码和同一行中文名称 | 仅用人民币合并定期报表。明确区分零和空，冲突的非空科目值留缺。科目映射与实现见下方链接。 |
| Fuyao 分红 | `ticker`、`ex_date_ms`、`dividend_per_share` | 只展示已到除权除息日的正现金分红事件，口径为每股税前金额。Fuyao 不可用时展示证据缺口。 |
| 巨潮公告及 TDX 回退 | `巨潮(cninfo)` 的 `date`、`title`、`adjunct_url`。TDX 回退按适配器返回 | 公告发布日期单列，标题只用于提示，不由关键词推导事件已兑现。保留可识别的巨潮 PDF 链接。列表受接口分页和关键词范围限制。 |

中线同比只在本期和去年同报告期都有有效值时计算。上年基数为负且本期转正时标记扭亏。上年基数为零或负数的其他情况只提示基数边界。长线的现金差额为经营现金流量净额减购建固定资产、无形资产和其他长期资产支付的现金。资产负债率按同份资产负债表的负债合计除以资产总计。

## 取数与运行

短线每股读取一个 25 条日 K 序列，收盘缓存按目标数据日隔离，同批异动按每 50 股一组请求。中线取两张季度报表，长线取三张年度报表。整张报表降级有明确来源标注。各报告只请求正文会消费的数据，通过现有公共适配器限流。生产路径不读取研究归档。

字段来源与单位见[主注册表](field_verification/field_registry.json)和[新浪三表科目复核](field_verification/adjudications/20261115_sina_financial_item_semantics.md)。字段选择、日期校验和降级入口见[报告取数代码](../core/research_report_data.py)。
