# 字段轮转第209轮：核验东财 IPO 记录的证券内部标识

日期：2026-12-15。基线 17.9.79，版本 17.9.80。仅使用保留期归档，未执行采集或补采。

## 裁决与范围

`东财-event_dc(IPO发行记录)::ipo_calendar[].SECURITY_INNER_CODE` 为东财 IPO 记录中的证券内部标识文本。依据是两个明确来自东财数据中心的精确响应路径，在同一证券上的标识逐一相等；龙虎榜路径此前已[核验](../adjudications/20261129_eastmoney_lhb_field_semantics_evidence.md)。该结论不声明编码的官方全量命名空间、生成规则或永久稳定性，也不将两个接口视为可替换。

## 证据与限制

项目 [`ipo_calendar()`](../../../stock_common/sc_datasource/_events.py) 调用 `RPTA_APP_IPOAPPLY` 并原样保留行键；[`market_sources.dragon_tiger_today`](../adjudications/20261129_eastmoney_lhb_path_identity.md) 来自 `RPT_DAILYBILLBOARD_DETAILSNEW`。两者均使用东财数据中心；它们是同提供方的不同报告，不计作独立来源。前者的 `SECURITY_INNER_CODE` 与 `ORG_CODE` 是不同键，不能因二者均为唯一代码就推定同义。

遍历保留期成功的 IPO 与龙虎榜响应，按证券代码比较，并核对带市场后缀的 `SECUCODE`。IPO 共 61 个证券内部码，龙虎榜覆盖 46 个不同证券；交集为 7 个证券，7/7 内部码和 `SECUCODE` 均相同，且未见一个内部码指向多个证券。其余 54 个 IPO 证券未在所存龙虎榜数据中出现，未作跨接口数值验证。该比较验证身份角色，未证明编码规则或所有历史证券的稳定性；IPO 是发行事件记录，龙虎榜日期是上榜事件日，不把不同事件日当成同日行情样本。

逐证券结果见[全量交集表](20261215_eastmoney_ipo_security_inner_code_round209.csv)，逐归档原文件与元数据摘要见[清单](20261215_eastmoney_ipo_identity_manifest_round209.json)。没有据此核定 `ORG_CODE`；它需要可识别同一机构对应多证券的证据或第一方机构标识契约。
