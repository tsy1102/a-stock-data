# 2026-12-05 CLS `suspend_num` 单源实证

## 裁决范围

目标为精确路径 `市场源(market_sources)::cls_market_emotion.up_down_dis.suspend_num`。本裁决只确认该 CLS 响应字段表示停牌证券家数；不创建跨来源映射，不确认 CLS 统计全集、盘中临停是否计入、退市整理/特殊证券规则或接口的一般数据日期规则。

## 采集路径与历史样本

- 项目固定依赖 `levistock==0.1.8`。`stock_common/sc_datasource/_misc.py::get_cls_market_emotion()` 调用 `levistock.market_emotion_cls()`，并将其非空响应字典原样返回；归档路径为 `raw_market_sources.json::cls_market_emotion.up_down_dis.suspend_num`。该第三方包装层只提供候选字段标签，不视为财联社官方 schema。
- 按 `scripts/capture_retention.py` 的 `MIN_CAPTURE_DATE=2026-10-15`，既有路径审计覆盖 45 个日期目录，其中 31 个目录有完整 CLS 响应并包含该路径。29 个目录是该次实际调用且成功的 CLS 样本，另 2 个目录只补采其他 `selected_units`，保留的 CLS 内容不是该次新观测。29 个有效响应中的字段值均为非负整数，范围 3–11，完整路径在 CLS 子树中各出现一次。逐目录值、来源状态、路径计数及 raw/meta SHA-256 见[结构化审计表](../research/20261205_market_sources_up_down_dis_leaf_audit.csv)。
- 正式日期比较只采用 2026-12-04 这一条有同响应日期锚的样本。`meta.json` 记载目标日期 `20261204`、采集日期 `20261205`、盘后阶段；市场源请求实际开始于 2026-12-05 04:41:56。CLS 本身没有暴露 `source_as_of_date`，不能仅据目录、目标日期或请求时间推断。既有路径审计确认：同一条 CLS 响应的 `up_ratio_num=37`、`up_open_num=27`、`up_ratio=58.00%` 与财联社 2026-12-04 收盘资料吻合，因此仅将该条记录作为 12-04 值见证；既有依据见[路径与日期审计](20261205_market_sources_up_down_dis_leaf_paths.md)。
- 该 raw 样本中目标值为 `suspend_num=4`；raw SHA-256 为 `8ff31237cda566b1fd46046a718f0ae9fcec8e9faa3d84ac3f6b39e2e3a164f1`，meta SHA-256 为 `d296bbb3704d03af835ef46f5f24c9b7ac5f76376341ab490740bbfecf298b0d`。

## 2026-12-04 对照证据

每日经济新闻于 2026-12-04 09:02 报道“镇洋发展、华锐精密、*ST清越、*ST岭南停牌”，列出 4 只。另一份逐日停复牌清单将 2026-12-04 统计为全天停牌 4 只、日内停牌 0 只，并列出同样四只证券。该清单是第三方汇总，不作为官方 schema；四只证券的停牌事实另逐一核对发行人正式公告：

| 证券 | 官方公告所示停牌事实 |
| --- | --- |
| *ST清越（688496） | 2026-09-11 起停牌；截至 2026-12-04 尚未摘牌，12-04 停牌清单仍列入 |
| *ST岭南（002717） | 公司公告确认自 2026-10-13 开市起停牌；12-04 清单仍列入 |
| 华锐精密（688059） | 2026-12-01 起停牌；12-05 公告股票于 12-07 复牌，故 12-04 仍处停牌期间 |
| 镇洋发展（603213） | 公司公告明确自 2026-12-04 开市起连续停牌 |

外部证据链接：

- [每日经济新闻：A股停牌提示，4 股今日停牌（2026-12-04）](https://m.nbd.com.cn/articles/2026-12-04/4667794.html)
- [2026-12-04 每日停复牌列表（第三方汇总，全天 4 只、日内 0 只）](https://www.zhunshangshi.com/tfp/?t=S)
- [688496 *ST清越停牌公告](https://static.cninfo.com.cn/finalpage/2026-09-11/1225558617.PDF)
- [002717 *ST岭南关于终止上市决定的公告，记载股票已自 2026-10-13 起停牌](https://static.cninfo.com.cn/finalpage/2026-11-03/1225653773.PDF)
- [688059 华锐精密停牌公告](https://static.cninfo.com.cn/finalpage/2026-12-01/1225698048.PDF)
- [上海证券交易所华锐精密公告页，列有 2026-12-05 股票复牌公告](https://www.sse.com.cn/assortment/stock/list/info/announcement/index.shtml?productId=688059)
- [603213 镇洋发展连续停牌公告](https://static.cninfo.com.cn/finalpage/2026-12-02/1225699037.PDF)
- [Levistock 固定提交的 CLS 适配实现](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/market/market_emotion_cls.py)（第三方实现，仅用于确认采集调用链）

因此，日期合格的 CLS 响应值 `4` 与同日列出的 4 只停牌证券一致；四只证券各有正式公告支持，没有已观察反例。历史响应中其他 28 条实际采集样本未逐条取得可确认的 CLS 数据日及完整同日清单，故不把它们计入正式语义比较；两个非新采集目录也排除。12-02、12-03 的媒体停牌提示和 CLS 历史整数值只能作为后续线索，不能代替来源日期锚或本轮正式样本。

## 定案与未决边界

定案：该精确 CLS 路径的基本角色为停牌证券家数，单位“只”。正式比较为一条经同响应锚确认日期的聚合观测，CLS 值 4 对照同日 4 只停牌证券；比较数 1、吻合数 1、反例数 0。四份发行人公告确认四只证券的停牌状态；新闻和第三方逐日清单用于确认当日总数及完整名单。

未定案：字段是否只统计全天停牌、是否纳入盘中临停，具体证券总体及特殊处理规则，CLS 响应通用刷新/数据日期规则。其它 28 条成功历史响应仅证明该字段非恒定整数，不作为日期合格的逐日对照。没有建立 CLS 与东财、KPL、KPH 或其他来源的字段映射。
