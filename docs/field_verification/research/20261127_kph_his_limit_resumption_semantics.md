# KPH `HisLimitResumption` `limit_tag` / `limit_count` 来源内实证

核验日期：2026-11-27。目标响应数据日：2026-11-26。

## 定案结论

- `开盘红(Levistock适配)::limit_tag`：KPH `HisLimitResumption` 响应中的涨停板描述文本；留存样本出现“首板”“N连板”“N天M板”。本结论只登记这些实际观察到的形式，不推断 `N天M板` 的窗口选取算法。
- `开盘红(Levistock适配)::limit_count`：与该描述配套的涨停板数值。样本中“首板”对应 1、“N连板”对应 N、“N天M板”对应 M，单位为“板”。“N天M板”中的 M 是窗口内板数，不据此称为当前连续连板高度。

这两条结论仅针对开盘红 KPH 的 `GetPlateInfo_w38/HisLimitResumption` 响应路径。没有使用开盘啦 KPL 样本，也不把结论外推到 KPH 的 `get_zttt` 涨停天梯、`HisDaBanList` 或任何其他端点；不创建跨源映射。

## 精确路径与响应映射

项目注册的目标身份为 `开盘红(Levistock适配)::limit_tag` 和 `开盘红(Levistock适配)::limit_count`。固定 `levistock==0.1.8` 客户端的 `get_his_limit_resumption()` 请求 KPH 历史主机 `apphis.kaipanhong.com`，调用 `GetPlateInfo_w38/HisLimitResumption` 并原样返回解析后的 JSON。该固定版本把 `StockList[*][9]` 标作连板描述、`StockList[*][10]` 标作连板数；项目注册路径按该适配层输出身份记录。第三方客户端说明只用于定位数组槽位，不当作开盘红官方字段字典。

官方开盘红[《功能介绍：复盘啦》](https://www.kaipanhong.com/article/40387)说明涨停天梯按涨停高度、日内涨停时间组织，并用于观察连板高度；它确认 KPH 产品语境，但没有发布该 API 的键级 schema。本次语义核验以 KPH 官方 API 响应中的配套标签和值及全样本核对为依据。

## 日期与完整样本

- 2026-11-27 约 05:30（北京时间）进行一次针对性公开接口研究请求；这不是第二次全量生产采集。请求前调用项目的 KPH 全局限流器预留请求槽位；固定客户端只发出一次 `POST`，参数为 `Date=2026-11-26`、`st=100`、`Index=0`、`a=GetPlateInfo_w38`、`c=HisLimitResumption`。
- 返回 JSON 的 `date` 明确为 `2026-11-26`，`errcode=0`，`nums.ZT=68`；14 个板块组共返回 68 条股票记录，数量与 `nums.ZT` 完全相等。请求上限 100 高于完整返回数。
- 逐行按已由固定客户端源码定位的 `StockList[*][6]` Unix 秒时间戳转换为北京时间，68/68 均落在响应日期。日期资格未使用自然运行日、目录名或请求日期替代。
- 68 条全部为 20 列数组、证券代码唯一、`limit_tag` 可解析、`limit_count` 为整数；68/68 与标签数值吻合，0 反例，0 缺失，0 排除。

| 标签形式 | 条数 | 实际映射例 | 数值结果 |
|:--|--:|:--|--:|
| 首板 | 49 | `000912` 泸天化：首板 | 1 |
| N连板 | 11 | `002144` 宏达高科：2连板 | 2 |
| N天M板 | 8 | `000678` 襄阳轴承：6天3板 | 3 |

全体 68 条逐行值及日期资格见[样本审计 CSV](20261127_kph_his_limit_resumption_20261126_samples.csv)。保存的解码 JSON 响应见[响应证据](20261127_kph_his_limit_resumption_20261126_response.json)，请求来源、版本、样本汇总和文件哈希见[证据清单](20261127_kph_his_limit_resumption_20261126_manifest.json)。响应通过客户端 `r.json()` 解码后保存；该文件哈希针对保存的 JSON 文本，不声称是 HTTP 线上字节摘要。

## 证据边界

- KPH 官网没有公开该接口的正式字段键级字典；字段槽位说明来自固定第三方包装层，并由官方 KPH 端点的完整返回样本验证。不会将包装层说明表述为 KPH 官方 schema。
- 不推断“ N天 ”统计窗口的长度选择、起算和筛选算法；字段语义足以确定标签文本与板数分量，算法细节不影响本次释义。
- KPH 与 KPL 是不同产品/API 来源身份，保持独立；本裁决没有读取或使用 KPL 数据。
