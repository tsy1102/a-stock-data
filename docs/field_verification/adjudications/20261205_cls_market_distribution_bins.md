# 2026-12-05 CLS 涨跌幅分布十档字段定案

## 裁决范围

本批只处理 `市场源(market_sources)` 中 CLS 市场情绪响应的十个涨跌幅分布计数：

`cls_market_emotion.up_down_dis.{up_2,up_4,up_6,up_8,up_10,down_2,down_4,down_6,down_8,down_10}`。

结论确认这些路径是上涨或下跌幅度分档中的证券计数，单位“只”。不确认 `market_sources` 的完整来源身份、底层 CLS API 的官方契约、精确筛选证券全集、区间边界包含关系、特殊板块涨跌幅阈值或服务端计算算法；不建立跨源映射。

## 精确采集路径

`scripts/capture_catalog.py` 将 `market_sources.cls_market_emotion` 登记为 `levistock.market_emotion_cls` 的输出，身份状态仍为 `unconfirmed`。`stock_common/sc_datasource/_misc.py::get_cls_market_emotion()` 调用该适配器并原样返回响应字典；采集器将其保存到 `raw_market_sources.json#/cls_market_emotion`。

项目固定 `levistock==0.1.8`。该版本锁定提交的[适配器实现](https://github.com/fleetinglife/levistock/blob/808d8187a6dd2a781dc51efeb1581f35d68e66c7/levistock/market/market_emotion_cls.py)记录了 CLS 请求地址 `x-quote.cls.cn/v2/quote/a/stock/emotion`，把 `body.up_down_dis` 原样放入输出，并逐项把十个键标为涨幅/跌幅区间家数；最高档标注含涨停或跌停。它是包装层的字段标签和路径映射证据，不是 CLS 官方 API 文档。

## 保留期样本核验

按 `MIN_CAPTURE_DATE=2026-10-15` 扫描全部 31 个日期目录中现存的 `raw_market_sources.json`：

- 其中 29 个目录有合格的 CLS 市场情绪响应；其余 2 个未作为 CLS 数值样本。
- 对 31 份完整 JSON 响应树逐键搜索十个目标叶名。29 个合格响应的 290 个字段观测均恰好出现一次，且路径严格为各自的 `$.cls_market_emotion.up_down_dis.<字段>`；未发现裸顶层路径、重复路径或其他容器路径。
- 29 个合格响应的十个值均为非负整数。五档 `up_*` 之和逐日等于同一响应的 `rise_num`，29/29；五档 `down_*` 之和逐日等于 `fall_num`，29/29。
- `up_10 >= up_num` 和 `down_10 >= down_num` 均为 29/29，支持最高档包含涨停/跌停计数。该关系不推导特殊板块的具体阈值或筛选规则。

2026-12-04 样本为 `rise_num=460`，上涨五档 `263+95+36+19+47=460`；`fall_num=5096`，下跌五档 `596+1388+1834+916+362=5096`。同一响应的 `up_num=39`、`down_num=62`，而最高档分别为 47、362。

逐字段、逐日期原值及 raw/meta SHA-256 见[分布值审计表](../research/20261205_cls_market_distribution_bins_audit.csv)；全部 31 份响应树中的精确路径盘点见[完整路径审计表](../research/20261205_cls_market_distribution_path_audit.csv)。日期资格沿用[同一 CLS 响应路径审计](../research/20261205_market_sources_up_down_dis_leaf_audit.csv)的逐日筛选结果；该判断只适用于对应 CLS 响应批次，不建立来源间或未来批次的日期继承规则。

## 定案释义

| 原始键 | 锁定包装层标签 | 定案范围 |
|:--|:--|:--|
| `up_2` | 涨幅 0–2% 家数 | 上涨分布最低档证券计数 |
| `up_4` | 涨幅 2–4% 家数 | 上涨分布第二档证券计数 |
| `up_6` | 涨幅 4–6% 家数 | 上涨分布第三档证券计数 |
| `up_8` | 涨幅 6–8% 家数 | 上涨分布第四档证券计数 |
| `up_10` | 涨幅 8–10% 家数（含涨停） | 上涨分布最高档计数；29/29 不小于同响应 `up_num` |
| `down_2` | 跌幅 0–2% 家数 | 下跌分布最低档证券计数 |
| `down_4` | 跌幅 2–4% 家数 | 下跌分布第二档证券计数 |
| `down_6` | 跌幅 4–6% 家数 | 下跌分布第三档证券计数 |
| `down_8` | 跌幅 6–8% 家数 | 下跌分布第四档证券计数 |
| `down_10` | 跌幅 8–10% 家数（含跌停） | 下跌分布最高档计数；29/29 不小于同响应 `down_num` |

区间标签按锁定包装层文档保留；边界数值究竟归入左档还是右档，以及 10%、20%、30% 等不同涨跌停制度在最高档中的内部处理，均未由接口方契约或逐证券清单核实，不能扩写为已证事实。

## 旧裸叶名处置

注册表原有十个 `市场源(market_sources)::up_2` 等身份没有完整路径且没有采集路径证据。全响应树审计未发现任何目标键作为裸路径或其他路径输出；每个键只对应上述一个精确 CLS 嵌套路径。因此逐一将旧裸身份标为 `disproved / retired_legacy_path`，并链接到相应的完整路径身份。该处置只退役未限定的旧身份，不否定当前响应字段。

## 证据边界

区间名称来自固定版本第三方适配器对 CLS 响应键的说明，算术关系来自本项目保留期内 29 个合格 CLS 响应。现有证据足以确认“同一情绪响应中的上涨/下跌分档家数”这一字段角色，并支持使用包装层标注的区间名称；但不能把包装层说明称为 CLS 官方定义，也不能由分档守恒关系反推出精确筛选股票池或边界算法。后续如接口响应结构或标签发生变化，应按完整路径重新核验。
