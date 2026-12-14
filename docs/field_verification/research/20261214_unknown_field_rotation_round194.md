# 未知字段轮转第 194 轮：定案东财 IPO `PREDICT_ONFUND_UPPER`

日期：2026-12-14。基线版本：17.9.64；本轮版本：17.9.65。目标为 `东财-event_dc(IPO发行记录)::ipo_calendar[].PREDICT_ONFUND_UPPER`。仅使用第191轮保存的东方财富 `RPTA_APP_IPOAPPLY` 响应、东方财富第一方页面/脚本和沪深交易所公开规则。本轮未运行项目采集或补采，未使用盘中行情。

## 结论

- 定案 `PREDICT_ONFUND_UPPER` 为网上顶格申购所需配售市值的预测金额，原始单位人民币元。该值仅在第一方页面规定的条件下作为 `TOP_APPLY_MARKETCAP` 的预测回退，不代表最终实际市值或申购上限。
- 保存响应100行中，47行非空且证券代码唯一；47/47 满足 `PREDICT_ONFUND_UPPER = PREDICT_ONAPPLY_UPPER × 10`。样本覆盖上交所科创板/主板和深交所创业板/主板，逐行数据见[审计表](20261214_eventdc_ipo_predict_onfund_upper_audit_round194.csv)。
- 上交所2025年现行网上发行细则和深交所主板申购规则均为每5000元市值对应500股申购单位，与每股10元的市值关系相符。预测与实际有偏差的记录也保留，防止把预测字段误当成最终值。
- 发现东财第一方前端将原始预测金额直接渲染到标注“万元”的列，没有做 `/10000` 缩放。项目主字典记录原始单位为元；如未来用于万元显示，必须换算。该问题只在东财页面映射中发现，本轮不修改采集代码或报告消费者。

## 证据与边界

- 项目 `ipo_calendar_recent()` 请求 `RPTA_APP_IPOAPPLY` 并透传响应原键到 `raw_event_dc.ipo_calendar[]`。保存响应 SHA-256：`6b2cc1f946a6bb8c7e108c17581b46069333ccaa8f7460cdb8adc6a2d9248e32`；目标键在100/100行存在、47行非空，53行为空。
- 东方财富[新股申购页](https://data.eastmoney.com/xg/xg/default.html)将 `TOP_APPLY_MARKETCAP` 标为“顶格申购需配市值（万元）”，并说明斜体值是预估值。其[第一方脚本](https://data.eastmoney.com/newstatic/js/xg/xglist.js)将 `PREDICT_ONFUND_UPPER` 列入 `RPTA_APP_IPOAPPLY` 请求；未上市且实际 `TOP_APPLY_MARKETCAP` 为空或为0时，以它作为预测回退。脚本 SHA-256：`001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`。
- 单位核对采用[上交所2025年3月修订实施细则](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/issue/c/c_20250515_10778982.shtml)与[深交所主板新股申购规则说明](https://www.szse.cn/www/investor/institute/rules/t20230601_600765.html)。两者给出每5000元市值对应500股申购单位；保存样本中所有47条预测值均满足每股10元关系。
- 羲禾科技（688815）：预测上限7500股、预测市值75000元，折为7.5万元；响应中的当前申购上限7500股、`TOP_APPLY_MARKETCAP` 7.5万元。优邦科技（301639）：预测11500股/115000元，响应当前值6500股/6.5万元，证明预测可能不同于后续实际值。
- 响应没有 HTTP `Date`，文件保存时刻不作为来源业务日期。这里确认的是预测金额含义和单位，不推断行情 `as_of_date`、IPO事件更新时间或计算算法。字段只对东财这一完整路径定案，不新增跨来源映射。
- 该路径没有数据缺失：响应100行均有该键，空值属于字段值，不是采集路径缺失；因此没有补采，也没有写入日频行情碰撞样本。

## 注册表与破解队列

- 先用来源契约裁决登记官方页面到精确运行路径的映射，再用来源内实证裁决确认预测语义和人民币元单位。逐源注册表状态为 `verified_by_empirical_addendum`；不创建 `mappings`。
- 日常未知字段：340 → 339；完整注册表未知字段：460 → 459；东财 IPO `runtime_path_unregistered`：28 → 27；捕获路径已登记数：164 → 165。
- `collision_target_reviews.json` 中保留历史激活记录；碰撞入口在应用搁置筛选前先从候选池排除 registry `verified` 身份，因此本字段不会再次进入默认破解目标。该顺序见 [`collide.py`](../../../scripts/collide.py) 的候选目标构造。
- 完整回归首次发现 CLS `int`、`list` 两条暂缓审查的整份注册表哈希失效。逐项比较本轮前 HEAD 与当前 `source_fields` 及 `fields` 聚合条目，两条 CLS 记录均完全未变；第172轮 token scan 和完整性审计脚本哈希也未变。故只将两条审查引用中的注册表哈希从 `0be1137e…` 更新为本轮 SHA-256 `14bb7604…`，并明确本轮变化仅涉及东财 IPO 目标；字段状态与暂缓结论均未改变。CLS 暂缓模块18项回归全部通过。
- 后续仍按活动目标队列轮转。`PREDICT_ONFUND_UPPER` 不因相邻预测字段、相同数值或其他来源接口自动创建映射。

## 本轮变更

- 更新 [`field_registry.json`](../field_registry.json) 并由项目工具重生成字段视图；新增来源路径定案、逐行审计表和研究日志。
- 更新 registry parity 回归断言，核对路径状态、规范名、单位、证据 ID、原始样本条数及47条公式。
- 版本升级至 17.9.65。仓库没有 `[build-system]`、`setup.py` 或独立包构建目标；按项目规定执行 [`run_offline_checks.ps1`](../../../scripts/run_offline_checks.ps1) 完整验收。最终验收结果记录在本节末尾。

## 回归结果

完整离线验收首次运行发现12项失败：11项是上述 CLS 暂缓证据哈希已失效导致的预期 fail-open，另1项是 parity 测试的 verified 路径白名单未加入本轮新增字段。逐项核对后只刷新两条 CLS 整表哈希，并将 IPO 字段加入 parity 白名单；定向回归 `test_collision_target_reviews.py` 18/18、`test_capture_evidence_preserves_adjudicated_status_and_traceability` 1/1 通过。完整离线验收复跑通过：语法337文件、mypy 306文件、Black 318文件（0项需格式化）；AxData摘要、数据访问、字典同步、canonical contract、registry双重parity全通过；离线测试1990 passed、1 skipped、52 deselected、12 subtests passed（802.44秒）。仓库无独立 Python 包构建目标；本轮完成项目规定的完整离线验收。`git diff --check` 在提交前复核。
