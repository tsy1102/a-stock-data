# 未知字段轮转第202轮：隔离退役与未归属历史路径

日期：2026-12-14。基线版本：17.9.72；本轮版本：17.9.73。本轮先按注册表完整来源身份和项目审阅过滤器盘点开放目标；没有语义定案，也没有采集或补采。

## 结论

本轮开放的120条未验证身份中，111条属于无精确运行时路径的 `Levistock历史未归属` 历史记录，9条属于已退役且底层提供方未确认的 FTShare 托管 MCP。两组都没有可用于当前日频碰撞的合格新 raw 样本；将它们逐字段登记为 `deferred`，保留 `unverified` 语义状态，不改主字典、来源映射或采集逻辑。

状态过滤器实测：本轮前注册表未验证 451 条，审阅台账可用且无哈希警告，开放 120 条、已暂缓 331 条；登记后预期开放0条、暂缓451条。未知字段没有减少，这不是破解完成；重开需取得相应精确接口身份与合格原始证据。

## FTShare 托管 MCP：当前不可复核

`source_lineage.json` 和来源核对记录说明旧 FTShare MCP 已退役，公开仓库只有托管服务的工具说明，不含服务端实现；底层提供方未确认。保留期内仅有以下三份 `raw_ftshare.json`。三份对应来源状态均为 `failed`，`market.limit_up_pool_yesterday` 都是空列表，没有一行可用于这9个涨停池字段的样本。镜像文档中的2026-08样例早于项目 `MIN_CAPTURE_DATE=2026-10-15`，也不是留存 raw，不能恢复为本轮正式样本。

| 目录/目标数据日 | 来源状态 | meta 中的来源日期记录 | 昨日涨停池行数 | raw SHA-256 | meta SHA-256 |
|:--|:--|:--|--:|:--|:--|
| 20261015 | `failed` | `20261015`（未据此认定有效） | 0 | `32b0480847db6dbb10e88e89e3d2ec02634022e22f27a0cc52c1c2c5393a58da` | `329844a06aafa37023a2f23ce3437aa8561b2e6e60e4345cbd4666162b4f1618` |
| 20261016 | `failed` | `20261016`（未据此认定有效） | 0 | `06732843cb753178990693693be4a46a8ebec5434cf9381b6fa319f08f6e2a6f` | `7d4adb5550fa4a6bc9a51b3e88eadec0d072b87fe35bfeaf144e846b31132918` |
| 20261019 | `failed` | `20261019`（未据此认定有效） | 0 | `84d0e9491dc749988bbc6b260c4fd9ad8621a12beda387a6603056e12d394b20` | `c27ee14b9ae41a52510bdf533863f60ce5880118418a995897b3f8990e431850` |

当前 `FTShare REST` 是独立注册身份，公开 REST 合约和响应结构不同；不能把相似字段名当成旧 MCP 的来源内定义或替代证据。此托管服务已退役，因此12月14日盘后请求别的接口不能补出该旧身份的样本，也不构成合理补采目标。

本组字段：

- `FTShare::first_limit_up_time`
- `FTShare::limit_up_break`
- `FTShare::limit_up_break_count`
- `FTShare::limit_up_enter`
- `FTShare::limit_up_price`
- `FTShare::ready`
- `FTShare::status`
- `FTShare::symbol`
- `FTShare::trade_date`

重开条件：项目恢复同一 FTShare MCP 服务并确认具体 endpoint/tool、响应契约和底层来源；至少取得保留边界内、来源日期合格的同一路径原始样本。不得从 FTShare REST 或其他来源迁移同名字段。

## Levistock 历史未归属：不能当作一个独立来源

来源核对已确认 `fleetinglife/levistock` 是多源客户端包装库；项目已逐方法归属其中可识别的 CLS 与 KPH 路线。剩余 `Levistock历史未归属` 记录没有方法名、endpoint、参数或可定位的运行时 raw 路径，不足以判定它们来自 KPH、CLS 或其他底层接口。不得将整组计作独立来源，也不得仅凭字段常见名称归入某一家。

本组字段：

- `Levistock历史未归属::amount`
- `Levistock历史未归属::amplitude`
- `Levistock历史未归属::category`
- `Levistock历史未归属::change`
- `Levistock历史未归属::change_pct`
- `Levistock历史未归属::change_rate`
- `Levistock历史未归属::change_type`
- `Levistock历史未归属::circ_market`
- `Levistock历史未归属::circ_mv`
- `Levistock历史未归属::circ_share`
- `Levistock历史未归属::close_price`
- `Levistock历史未归属::close_seal_amount`
- `Levistock历史未归属::content`
- `Levistock历史未归属::continuous`
- `Levistock历史未归属::dapan_flow`
- `Levistock历史未归属::date`
- `Levistock历史未归属::diagnose_date`
- `Levistock历史未归属::dict`
- `Levistock历史未归属::down_0pct_to_1pct`
- `Levistock历史未归属::down_1pct_to_5pct`
- `Levistock历史未归属::down_5pct_to_limited`
- `Levistock历史未归属::down_limit`
- `Levistock历史未归属::down_limited`
- `Levistock历史未归属::filter_st`
- `Levistock历史未归属::first_zt_time`
- `Levistock历史未归属::float_mv`
- `Levistock历史未归属::goodwill_scale`
- `Levistock历史未归属::goodwill_to_net_assets_ratio`
- `Levistock历史未归属::hs300_index`
- `Levistock历史未归属::hs300_week_change_ratio`
- `Levistock历史未归属::large_net`
- `Levistock历史未归属::large_pct`
- `Levistock历史未归属::last_px`
- `Levistock历史未归属::last_zt_time`
- `Levistock历史未归属::limit_up_pool_yesterday`
- `Levistock历史未归属::main_inflow`
- `Levistock历史未归属::main_net`
- `Levistock历史未归属::main_pct`
- `Levistock历史未归属::market_cap`
- `Levistock历史未归属::market_focus`
- `Levistock历史未归属::market_focus_change`
- `Levistock历史未归属::market_focus_rank`
- `Levistock历史未归属::market_index_all_em`
- `Levistock历史未归属::market_snapshot`
- `Levistock历史未归属::mid_net`
- `Levistock历史未归属::mid_pct`
- `Levistock历史未归属::name`
- `Levistock历史未归属::net_profit_scale`
- `Levistock历史未归属::net_profit_yoy_ratio`
- `Levistock历史未归属::open_times`
- `Levistock历史未归属::org_participate`
- `Levistock历史未归属::participation_wish`
- `Levistock历史未归属::participation_wish_5days`
- `Levistock历史未归属::participation_wish_5days_change`
- `Levistock历史未归属::participation_wish_change`
- `Levistock历史未归属::pb`
- `Levistock历史未归属::pe_dynamic`
- `Levistock历史未归属::pe_static`
- `Levistock历史未归属::pe_ttm`
- `Levistock历史未归属::plate_code`
- `Levistock历史未归属::pledge_company_count`
- `Levistock历史未归属::pledge_deal_count`
- `Levistock历史未归属::pledge_summary`
- `Levistock历史未归属::pledge_total_market_value`
- `Levistock历史未归属::pledge_total_ratio`
- `Levistock历史未归属::pledge_total_shares`
- `Levistock历史未归属::pre_close`
- `Levistock历史未归属::prev_turnover`
- `Levistock历史未归属::price`
- `Levistock历史未归属::probe_trading_day`
- `Levistock历史未归属::resume_time`
- `Levistock历史未归属::sector`
- `Levistock历史未归属::sector_ranking_kph`
- `Levistock历史未归属::sector_stocks_his_kph`
- `Levistock历史未归属::secu_code`
- `Levistock历史未归属::secu_name`
- `Levistock历史未归属::security_code`
- `Levistock历史未归属::sh_change_pct`
- `Levistock历史未归属::sh_close`
- `Levistock历史未归属::shares`
- `Levistock历史未归属::small_net`
- `Levistock历史未归属::small_pct`
- `Levistock历史未归属::speed`
- `Levistock历史未归属::stock_code`
- `Levistock历史未归属::stock_name`
- `Levistock历史未归属::suspend`
- `Levistock历史未归属::suspend_time`
- `Levistock历史未归属::suspension_list`
- `Levistock历史未归属::suspension_type`
- `Levistock历史未归属::sz_change_pct`
- `Levistock历史未归属::sz_close`
- `Levistock历史未归属::time`
- `Levistock历史未归属::title`
- `Levistock历史未归属::total_market`
- `Levistock历史未归属::total_mv`
- `Levistock历史未归属::total_score`
- `Levistock历史未归属::ts_code`
- `Levistock历史未归属::turnover_pct`
- `Levistock历史未归属::turnover_rate`
- `Levistock历史未归属::unlock_by_date`
- `Levistock历史未归属::up_0pct_to_1pct`
- `Levistock历史未归属::up_1pct_to_5pct`
- `Levistock历史未归属::up_5pct_to_limited`
- `Levistock历史未归属::up_limit`
- `Levistock历史未归属::up_limited`
- `Levistock历史未归属::vol_ratio`
- `Levistock历史未归属::volume`
- `Levistock历史未归属::xlarge_net`
- `Levistock历史未归属::xlarge_pct`
- `Levistock历史未归属::zt_count`
- `Levistock历史未归属::zt_days`

重开条件：逐字段找回原始客户端方法/endpoint/参数及底层提供方映射，并取得与该精确路径一致、日期合格的原始记录；仅有包装仓库的通用字段表或同名字段不够。

## 未采集与日期边界

最新全历史碰撞报告的行情窗口截至2026-12-11，主攻目标和新候选均为0。其后没有因为目录日期缺失而发起采集：当前开放身份不属于可请求的活跃采集路由，目标源无法靠盘后补采恢复。未发出盘中请求，也没有把其他来源数据并入这些历史身份。

公开网页复核了[东方财富新股数据页](https://data.eastmoney.com/xg/)与[估值分析页](https://data.eastmoney.com/gzfx/list.html)：页面有“发行市盈率”和“PE(TTM)”等展示列，但页面标签不能绑定本项目 IPO 数据路径中的精确字段键、时间口径及其用途。因此未把 `ipo_calendar[].PE_TTM` 从已知名称升级为定案。

## 证据完整性

- `field_registry.json`（本轮输入）SHA-256：`5432c29cf7baf556c8a0e911bb80c645c8b8e47c6e14db9420c9084f190e0970`。
- `docs/field_verification/source_lineage.json` SHA-256：`8930c85d81237e90062707d2f9b3133f686c8888c21927473d9a09464a2276c5`。
- `docs/field_verification/source_identity_reclassifications.json` SHA-256：`9521e6ec0a083cbe9b1a08a973edb3a27495ce0f4780a805d0bf889265bdb140`。
- `docs/levistock_source_reconciliation_20261010.md` SHA-256：`1a5721cdf3bfb07ce6e2f6983c75294d1694181041bf66a06db8b4d0e333550b`。
- `docs/verify/levistock_field_verify.md` SHA-256：`257e3a44011020b5d7143ddf0460ad33601b3a2e745559bea0324648b061142b`。
- `docs/verify/ftshare_fields_mirror.md` SHA-256：`c5a69435a8ff18ee9565c902cc108cf0f0ca3d772202430858c888db851536d2`。
- `docs/verify/ftshare_rest_contract.md` SHA-256：`15656b15db83d28fe1c9fd4b6ca04e8ea5c2d294e0a9a9807e088e859591c820`。
- `docs/field_verification/collision_research_20261214/exploratory/20261214/r197/20261214_collision_report.md` SHA-256：`a1b03e881576886e20db6e3158c88a1ee4f2ee1fed933a9b597f97f02a9c91a7`。
- FTShare三份 retained raw/meta 的逐日摘要见上表；核对窗口遵守 `scripts/capture_retention.py` 的保留起点。
- 12月14日全历史碰撞报告：[`20261214_collision_report.md`](../collision_research_20261214/exploratory/20261214/r197/20261214_collision_report.md)。
- 项目来源判断：[`source_lineage.json`](../source_lineage.json)、[`Levistock来源核对`](../../levistock_source_reconciliation_20261010.md)、[`FTShare MCP字段镜像`](../../verify/ftshare_fields_mirror.md)、[`FTShare REST契约`](../../verify/ftshare_rest_contract.md)。

## 状态与版本

- 未验证字段：完整注册表 451 条、日常队列331条；本轮前后语义状态均不变。
- 目标审阅台账：本轮前 333 条；追加 120 条按来源范围隔离的字段级暂缓记录。
- VERSION：17.9.72 → 17.9.73。
- 本轮没有获得新的字段语义定义；所有受影响字段仍为未知，仅退出没有当前原始路径的重复轮转。
- 2026-12-15完整离线验收通过：语法337文件、mypy306文件、Black318文件且无需格式化；数据访问、字典同步、canonical contract、registry双重parity均通过；测试1992 passed、1 skipped、52 deselected、12 subtests（857.64秒）。项目无独立Python包构建目标。
- 验收通过后本地提交，不推送远端。
