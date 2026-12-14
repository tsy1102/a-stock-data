# 未知字段轮转第201轮：审查东财事件接口五条身份/占位路径

日期：2026-12-14。基线版本：17.9.71；本轮版本：17.9.72。本轮从当前日常来源队列中选取尚未登记复核记录的5条完整路径：东财 IPO 的 `ORG_CODE`、`SECURITY_INNER_CODE`，以及东财可转债的 `BOND_COMBINE_CODE`、`MARKET`、`CONVERT_STOCK_PRICEHQ`。没有运行日常采集或补采。

## 结论

5条路径全部保持 `unverified`，复核表登记为 `deferred`；不修改主字典、采集器或来源映射。

| 完整路径 | 合格保留样本 | 核验结果 |
|:--|:--|:--|
| `东财-event_dc(IPO发行记录)::ipo_calendar[].ORG_CODE` | 2026-12-08 目标数据日快照的20条 IPO 记录均非空、20个不同值 | 东方财富详情页与第一方 `xglist.js` 未将该键绑定到显示字段；代码唯一性不能单独确定它识别的是发行人、组织还是其他对象。 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].SECURITY_INNER_CODE` | 同20条记录均非空、20个不同值 | 第一方页面/脚本未给出定义，也没有证据说明其命名空间及与股票代码、`ORG_CODE` 的区别；保留为未知内部标识候选。 |
| `东财-event_dc(可转债列表)::convertible_bonds[].BOND_COMBINE_CODE` | 500条均非空、500个不同值 | 编码形态及唯一性不说明代码组成或业务用途；官网详情页没有此列的标签或解释。 |
| `东财-event_dc(可转债列表)::convertible_bonds[].MARKET` | 500条都有该键，500条均为空；同记录 `TRADE_MARKET` 有值 | 空占位不是采集遗漏；不能将 `TRADE_MARKET` 的交易市场口径转给不同的 `MARKET` 路径。 |
| `东财-event_dc(可转债列表)::convertible_bonds[].CONVERT_STOCK_PRICEHQ` | 500条都有该键，500条均为空 | 官网显示“正股价(元)”，但项目及第一方展示绑定的是另一个键 `CONVERT_STOCK_PRICE`；不能按名称将含义转给 `PRICEHQ`。 |

可转债样本分布与逐条记录沿用第179轮对同一保留响应的完整审计，未重新请求或重复制造样本。来源内页面与脚本核验详见[公共网页记录](../adjudications/public_web/20261214_eventdc_identity_fields_round201.md)。

## 日期与采集边界

IPO 逐行审计使用 [`20261208_eventdc_ipo_identity_audit_round201.csv`](20261214_eventdc_ipo_identity_audit_round201.csv)。其 `capture_folder_date/data_date=20261208`，`run_date/capture_date=20261209`，`market_phase=closed`；`event_dc` 在 2026-12-09 00:54:01 完成。接口没有为这些标识字段提供独立 `as_of_date`。本轮只核对同一批次中的代码值和结构，不把目录日期、运行日或抓取时间称为字段业务日期。

可转债三个路径在保留 raw 中均已完整出现；其中两条为真实 null 值，另一条500/500有值。未发现请求缺失或采集错误，不触发补采。12月11日目录是一份仅含新浪、ZHB、KPH的窄范围快照，不能用它给12月8日字段补写日期；盘后新请求也不会自动成为12月11日来源数据。

## 证据定位

- IPO原始响应：[`20261208/raw_event_dc.json`](../20261208/raw_event_dc.json)，SHA-256 `87f30513c4a9133dbb7ae518b0a142188304723c757a7a259f642981102de614`；采集元数据 SHA-256 `286a5ce6f3bbf78d78f1919087fb2be223cf02ec86a6f5714b47b87c3c4cdf6b`。
- IPO标识逐行审计 CSV SHA-256 `5dedf5f52a04d19c5853f511162be58ae10178c99503c617ab0eea3740a3a36e`。
- 可转债逐字段覆盖与样本由[第179轮报告](20261213_unknown_field_rotation_round179.md)、[覆盖表](20261213_eventdc_convertible_detail_field_coverage_round179.csv)和[逐行样本](20261213_eventdc_convertible_detail_sample_rows_round179.csv)支持；本轮没有另行采集。
- 东方财富页面只核实可见业务标签；第一方前端脚本对这五个精确 token 的命中数为0。具体范围及 SHA-256 见[公共网页记录](../adjudications/public_web/20261214_eventdc_identity_fields_round201.md)。第三方字段注释未作为契约或定案证据。

## 后续重开条件

- `ORG_CODE`：东方财富第一方 schema/接口代码直接解释 `RPTA_APP_IPOAPPLY.ORG_CODE` 的对象与用途，并可用官方查询确认它与发行证券的对应关系。
- `SECURITY_INNER_CODE`：第一方资料明确解释其代码命名空间，并能区分它与证券代码及 `ORG_CODE`；同名字段或唯一值不足以重开。
- `BOND_COMBINE_CODE`：东方财富第一方 schema、脚本或详情页定义该字段的用途/组成规则，并可由官方记录复核。
- `MARKET`：该精确路径出现非空样本，且第一方资料说明编码范围；不得从 `TRADE_MARKET` 推导。
- `CONVERT_STOCK_PRICEHQ`：该精确路径出现非空样本，且第一方资料将它绑定到具体价格口径、单位和来源日期；不得继承 `CONVERT_STOCK_PRICE` 的标签。

## 状态与版本

- 日常来源未知字段：331，未变化；完整注册表未验证字段：451，未变化。
- 碰撞目标复核条目由328增至333；这5条均为 `deferred`，没有新活跃目标。
- VERSION：17.9.71 → 17.9.72。
- 本轮仅增加审计/网页证据和复核台账，更新版本及变更记录；完成全量离线验收后本地提交，不推送远端。
