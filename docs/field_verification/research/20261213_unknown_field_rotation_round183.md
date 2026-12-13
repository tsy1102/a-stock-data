# 未知字段轮转第 183 轮：定案东财 IPO 带市场后缀证券代码

日期：2026-12-13。基线版本：17.9.53；本轮版本：17.9.54。目标为 `东财-event_dc(IPO发行记录)::ipo_calendar[].SECUCODE`。本轮只确认该来源路径作为东方财富行情跳转所用带市场后缀证券代码的角色，不建立跨字段或跨来源映射。

## 运行路径与第一方契约

项目适配器 `stock_common/sc_datasource/_events.py::ipo_calendar_recent()` 请求东方财富数据中心 `reportName=RPTA_APP_IPOAPPLY`，响应 `data[*].SECUCODE` 原键保留在 `raw_event_dc.ipo_calendar[].SECUCODE`。

东方财富新股页第一方脚本 [`xglist.js`](https://data.eastmoney.com/newstatic/js/xg/xglist.js) 在 `columns.SECURITY_CODE` 的链接格式化器中读取 `item.SECUCODE.split(".")[1]` 作为市场后缀，并与当前行的证券代码拼成行情页地址。2026-12-13 直连核验脚本 SHA-256 为 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`；脚本没有显式版本号，因此以 URL、核验日期和内容哈希固定版本。由此确认 `SECUCODE` 在该页面的作用是提供行情跳转所需的市场限定证券代码。

第一方按样本原样拼接出的地址 [`https://quote.eastmoney.com/SZ000001.html`](https://quote.eastmoney.com/SZ000001.html) 可打开官方“平安银行(000001)”行情页，与样本 `SECUCODE=000001.SZ`、`SECURITY_CODE=000001` 的深圳后缀构造一致。该交叉验证只确认该条示例，不扩展未观察市场后缀的代码规则。

## 留存样本核对

审计 2026-12-08 保留的 [`raw_event_dc.json`](../20261208/raw_event_dc.json)，SHA-256：`87f30513c4a9133dbb7ae518b0a142188304723c757a7a259f642981102de614`。IPO 响应共 20 条；`SECUCODE` 20/20 非空，且每条的前六位均与同记录 `SECURITY_CODE` 完全一致。样本中 20/20 后缀均为 `SZ`，`TRADE_MARKET` 均为深圳证券交易所。逐行值、原始文件摘要及按第一方格式构造的行情页地址见[样本表](20261213_eventdc_secucode_samples_round183.csv)，SHA-256：`5b031c840c6df6929863029472b71751e849db457ff51d3736addf441e6af82e`。

样本全为深圳市场，故本轮只确证 `.SZ` 观察值；不推断上海、北京或港股后缀的完整枚举。`SECUCODE` 与 `TRADE_MARKET_CODE` 表达不同身份，不将二者合并或映射。

## 裁决边界与采集

依据第一方链接格式化逻辑和完整留存样本，将精确来源路径按 `verified_by_source_contract` 定案为“东方财富 IPO 记录中用于证券行情跳转的带市场后缀证券代码”。保留的业务范围是标识格式与行情链接用途，不推断其更新时间或其他接口的同名字段释义。

目标路径在 20/20 原始记录中存在，没有采集缺口。本轮未运行正式采集或补采；缺口不成立，不触发盘前/盘后补采，盘中没有启动采集。

## 验收与版本

注册表裁决后重建所有生成视图。注册表双重 parity、Python 语法（337 个文件）、mypy（306 个源文件）、Black（318 个文件，0 项需格式化）、AxData 摘要、数据访问、同步及 canonical contract 闸门均通过。定向回归 3 项通过；完整离线测试为 1,987 passed、1 skipped、52 deselected、12 subtests passed（770.25 秒）。完整 `scripts/run_offline_checks.ps1` 退出码为 0，`git diff --check` 通过。

本轮版本由 `17.9.53` 升至 `17.9.54`，仅作本地提交，不推送远端。
