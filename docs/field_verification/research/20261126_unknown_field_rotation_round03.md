# 未知字段轮动第 3 轮

> **范围补记（2026-11-27）**：本报告所列 10 个后续焦点包含未注册运行样本探针和项目派生字段；按当前 `field_registry.json` 与 `docs/unknown_fields.md` 复核，只有 `东财-ulist239(np/get)::f63`、`东财-ulist239(np/get)::f145`、`东财-push2(stock/get)::f131` 是对应的主字典路径，其中 `f145` 属于状态冲突而不是 661 条未验证队列。其余焦点的分类及证据见[第 4 轮目标范围校准](20261127_unknown_target_scope_round04.md)。

## 本轮结论

本轮对当前字典生成全历史碰撞报告后，审阅 11 个主攻目标。1 个字段达到单源上游契约定案条件：`TDX(双命名源)::unknown_2`。按固定 Easy-TDX 1.20.8 精确输出契约登记为：个股行情快照的舍入残差（约为 0）；指数行情快照的集合竞价成交金额/100。此为客户端解码输出契约，不是通达信官方原生协议字段定义，不建立跨源映射。

其余 10 个目标没有新增可区分替代假设的证据，继续留在未知目标中：

- `ulist239.f63`、`ulist239.f145`
- `kpl.raw_columns.col_02`
- `st_list.pct_change`、`st_list.price`、`st_list.st_type`
- `event_dc.ipo_calendar[].CURRENT_ONEWORD_NUM`、`event_dc.ipo_calendar[].PE_TTM`
- `sina[36]`
- `push2.f131`

恒零 `CURRENT_ONEWORD_NUM` 继续按低信息字段处理；不把恒零直接解释成无意义，也不凭候选字段名定案。`ulist239.f63`、`push2.f131` 和 KPL `col_02` 沿用既有反例/替代假设审查结论；本轮没有新证据推翻它们。ST 名单的三个字段仍有来源血缘缺口。

## `unknown_2` 证据与范围

- 固定上游 README、模型和 decoder 明确给出 `unknown_2` 的指数/个股分支；链接、revision 和源码定位见[单字段研究记录](20261126_tdx_unknown2_source_contract.md)及[结构化裁决](../adjudications/20261126_tdx_unknown2_source_contract.json)。
- 2026-11-24 盘后保留批次共 20 条个股记录：19 条为 `0`，北交所 `920118` 太湖远大为 `-2`。这支持上游所述“约为 0”的个股残差。样本不含指数记录，因此指数分支仅由上游契约支持。
- 历史 meta 没有记录实际 adapter。Easy-TDX fallback 归属根据专属旧行结构和项目 adapter 实现推断，并保留为推断。
- 2026-11-26 当前 ELTDX 主 adapter 不输出该旧路径。本裁决不声称该字段仍由当前主 adapter 采集，也不扩展到 `ZHB-tdxstat::stat.unknown_2`。
- `registry_parity_scope.json` 已删除该已登记路径；`decimal_point`、`unknown_5..unknown_8` 仍作为已观察但未定语义的运行路径保留。
- 聚合视图的“疑似合并文本”启发式将该条记录列为一项候选，因为释义包含两个证券类型分支和分隔符；复核确认这是同一协议槽位的条件释义，不是合并字段或脏文本。

## 碰撞与验收

裁决前报告：[当前字典 11 目标基线](../20261126/unknown_rotation_round03_current_dictionary/20261126_collision_report.md)。裁决后报告：[来源契约定案回归](../20261126/unknown_rotation_round03_post_source_contract/20261126_collision_report.md)。两次均读取 28 个保留期采集目录、28 个有效交易日、1,394 个字段路径和 1,674,105 条样本值。主攻目标由 11 降为 10；裁决后仍有 1 条 L4 线索、无新候选对。

主字典未知字段总数仍为 661：该 TDX 运行路径先前只登记在 parity 运行范围内，尚未计入字段注册表的未知字段数。本轮新增 1 条已验证逐源字段后，字段路径总数从 2,862 增至 2,863，日常来源路径从 2,718 增至 2,719。

本轮完成单源契约预览、应用、生成视图和裁决后全历史碰撞。首次全量测试发现一条测试仍把 `unknown_2` 当作范围例外；更新测试基线并补充已定案状态断言后，定向回归通过。最终 `run_offline_checks.ps1` 全部通过：1,698 passed、1 skipped、52 个 `real_network` 用例按默认策略排除、12 subtests passed；语法 302 个文件通过、Mypy 279 个源文件无问题、Black 285 个文件无格式问题，数据访问、字典同步、canonical contract、registry parity 闸门全部通过。另以 `compileall` 编译 `core`、`stock_common`、`scripts`、`tests`，通过。项目 `pyproject.toml` 仅配置开发工具，仓库没有 build backend、`setup.py` 或 `setup.cfg`，因此没有独立 Python 发行包构建目标。
