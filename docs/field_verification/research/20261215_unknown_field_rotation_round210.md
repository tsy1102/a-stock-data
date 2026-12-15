# 字段轮转第210轮：核验东财 IPO 机构标识

日期：2026-12-15。基线 17.9.80，版本 17.9.81。仅使用保留期归档及已有研究响应，没有执行采集或补采。

## 裁决与范围

`东财-event_dc(IPO发行记录)::ipo_calendar[].ORG_CODE` 是该 IPO 记录关联的东财机构标识文本。20 个可与东财估值响应对照的证券及 000011 的机构调研响应均同值；后者同时明确返回公司全称。这里只确认来源内的机构标识角色，不推断编码生成规则、跨市场合并规则或法律组织机构代码。

## 证据

项目 [`ipo_calendar()`](../../../stock_common/sc_datasource/_events.py) 透传 `RPTA_APP_IPOAPPLY` 原始行；同模块 `institution_survey()` 透传 `RPT_ORG_SURVEYNEW`。目标数据日 2026-12-14 的目录在 12-15 闭市阶段采集；其中 000011 的 IPO `ORG_CODE=10004095`，机构调研同股同码，`ORG_NAME=深圳市物业发展(集团)股份有限公司`。此名称对应发行人，不是调研机构名称。另有 2026-11-20 的东财 `RPT_VALUEANALYSIS_DET` 研究响应，20 个与 IPO 重叠证券的 `ORG_CODE` 均相同；它们是同提供方不同报告，不能算独立提供方。

[发行人年度报告摘要](https://static.cninfo.com.cn/finalpage/2026-03-28/1225045282.PDF)确认 000011 与 200011 是同一公司的 A、B 股；该报告不含东财内部码，因此不据此推断两个证券在东财中共用此码。

东财[新股页面](https://data.eastmoney.com/xg/xg/)的[第一方脚本](https://data.eastmoney.com/newstatic/js/xg/index.js)在另一条 `RPT_IPO_REVIEW` 路线上，用 `ORG_NAME` 展示名称，并以 `ORG_CODE` 和 `SECURITY_CODE` 组成公司详情链接。2026-11-23 保存的脚本 SHA-256 为 `1a546ee6275d52b7eecd07e2090fc86e3320c2b6c2942cc87f3138570c1b5e72`。这是相邻官方报告的对象角色旁证，不声称该脚本直接展示 IPO 的此键。

保留期 IPO 共 61 个证券；20 个在估值响应有同码，41 个没有估值交集。机构调研有 1 个带名称的 IPO 交集。逐证券值见[对照表](20261215_eastmoney_ipo_org_code_round210.csv)，文件哈希及元数据见[清单](20261215_eastmoney_ipo_org_manifest_round210.json)。未将不同事件日期视作同日行情。已定案的 `SECURITY_INNER_CODE` 是证券内部标识；两者不建立等价映射。样本未覆盖同一机构多证券的情形。
