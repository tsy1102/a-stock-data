# 未知字段轮转第 182 轮：定案东财 IPO 板块筛选代码

日期：2026-12-13。基线版本：17.9.52；本轮版本：17.9.53。范围仅为 `东财-event_dc(IPO发行记录)::ipo_calendar[].TRADE_MARKET_CST`。本轮确认该来源路径的字段角色及官方前端明确使用的分类码，不建立跨字段映射，也不补造未观察代码。

## 运行路径与第一方契约

项目适配器 `stock_common/sc_datasource/_events.py::ipo_calendar_recent()` 请求东方财富数据中心 `reportName=RPTA_APP_IPOAPPLY`，响应 `data[*].TRADE_MARKET_CST` 原键保存在 `raw_event_dc.ipo_calendar[].TRADE_MARKET_CST`。本轮只复核已留存的 [`20261208/raw_event_dc.json`](../20261208/raw_event_dc.json)，SHA-256：`87f30513c4a9133dbb7ae518b0a142188304723c757a7a259f642981102de614`；20 条记录均有目标路径。

东方财富新股页第一方脚本 [`xglist.js`](https://data.eastmoney.com/newstatic/js/xg/xglist.js) 按 `mkt` 查询参数，将 `TRADE_MARKET_CST` 用作板块筛选条件。2026-12-13 核验的脚本 SHA-256 为 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`；脚本无显式版本号，以 URL、核验日期和内容哈希固定版本。东方财富[新股申购页面](https://data.eastmoney.com/xg/xg/?mkt=zh)展示沪市主板、科创板、深市主板、创业板、北交所等分类。

第一方筛选映射明确为：

| 前端筛选键 | 第一方筛选条件 | 页面分类 |
|:--|:--|:--|
| `hzb` | `TRADE_MARKET_CST="0101"`，且 `SECURITY_TYPE_CODE` 属于普通证券类型 | 沪市主板 |
| `kcb` | `TRADE_MARKET_CST="0102"`，且 `SECURITY_TYPE_CODE` 属于普通证券类型 | 科创板 |
| `szb` | `TRADE_MARKET_CST="0201"` 且 `SECURITY_TYPE_CODE="058001001"` | 深市主板 |
| `cyb` | `TRADE_MARKET_CST="0202"` 且 `SECURITY_TYPE_CODE="058001001"` | 创业板 |

北交所分支以 `SECURITY_TYPE_CODE="069001017"` 筛选，没有据此为北交所推导 `TRADE_MARKET_CST` 值。

## 留存样本核对

20 条同接口原始记录的 `TRADE_MARKET_CST` 全部为 `0201`。20 条 `TRADE_MARKET` 均为深圳证券交易所；其中 19 条 `MARKET` 为“深交所主板”，1 条为“深交所风险警示板”。对应 `TRADE_MARKET_CODE` 也分别为 19 条 `069001002001` 和 1 条 `069001002005`。因此样本支持 `0201` 是页面用于深市主板的板块筛选码，同时显示该码不等同于 `TRADE_MARKET_CODE` 或 `MARKET`，也不区分这批数据中的风险警示状态。

逐行记录、采集目录、原文件摘要及并列市场字段见[样本表](20261213_eventdc_trade_market_cst_samples_round182.csv)，SHA-256：`33359fc13b503808f2fc87cfcf89380c249eb19a6deb190547ab9bdd5309513f`。采集目录名在此只用于定位历史文件，不用作 IPO 字段的业务数据日期；本结论来自稳定的分类契约，不依赖该样本的行情日期。

## 裁决边界

将目标路径按 `verified_by_source_contract` 登记，含义为东方财富 IPO 记录中用于新股页面市场板块筛选的分类代码。官方前端明确给出四个已观察分类码及使用条件；只确认这些明确列出的条件，不扩展完整码表或推断其他接口的同名字段含义。

自动生成的聚合复核视图会因释义列出多个分类码而将本条计入“疑似合并文本”启发式清单。该提示不表示路径被拆分或与其他字段合并；本轮人工核对后仍按单一字段保留，并在释义中明确不等同于 `TRADE_MARKET_CODE` 和 `MARKET`。

本轮没有采集路径缺口，20/20 样本字段均存在；没有运行正式采集或补采。因缺口不成立，不触发盘前/盘后补采；盘中没有启动采集。仍未知的 `MARKET_TYPE`、`MARKET_TYPE_NEW`、`BOARD_CODE` 等路径保持原状态，不用相似中文标签或恒定样本值推断。

## 验收与版本

注册表裁决后重建所有生成视图。注册表双重 parity、Python 语法（337 个文件）、mypy（306 个源文件）、Black（318 个文件，0 项需格式化）、AxData 摘要、数据访问、同步及 canonical contract 闸门均通过。完整离线测试为 1,987 passed、1 skipped、52 deselected、12 subtests passed（765.64 秒）；完整 `scripts/run_offline_checks.ps1` 验收通过，`git diff --check` 通过。

版本由 `17.9.52` 升至 `17.9.53`。本轮只作本地提交，不推送远端。
