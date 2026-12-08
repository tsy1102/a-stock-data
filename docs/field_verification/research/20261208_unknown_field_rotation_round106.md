# 未知字段轮动第 106 轮：拆分并核验市场源 `color`

## 本轮结论

- 退役 `市场源(market_sources)::color` 旧裸身份：它不对应唯一字段，13 个合格盘后 raw 中没有根路径 `color`，只有三个不同完整路径。
- 定案 `市场源(market_sources)::kpl_up_down.__raw_response__.list.color`：在项目固定 `VerSion=5.23.0.4 / apiv=w44` 下，该码与同响应 `bl` 正负方向一致，`1=正`、`2=负`。12 个完整响应中 12/12 一致；未观察到零值/其他代码，不外推版本，也不声称是 KPL 官方公布的键级定义。
- 定案 `市场源(market_sources)::plate_rotation_matrix.plates[].cells[].color`：它是适配器从矩阵 HTML 样式提取的红/绿显示 token。2,400 个重叠单元格观察对应 521 个唯一日期×板块坐标；504 个红色正值、17 个绿色负值，无反例。29 个坐标在不同盘后快照中的数值出现修订，但颜色及数值正负一致，因此未把重叠快照计成独立日期。
- 将 `市场源(market_sources)::plate_rotation_top[].color` 标为项目派生输出：采集器从矩阵第一格复制颜色，120/120 精确一致，不是另一个上游字段。
- 不触碰 `开盘啦(kpl)::color` 或其他来源的同名身份；不创建 KPL 与矩阵之间的跨源映射；不改来源谱系和采集逻辑。

## 样本资格与补采边界

本轮只读取第 105 轮筛定的 13 个盘后 `raw_market_sources.json`。每个目录均与 `meta.data_date` 匹配，`capture_market_phase=closed`；旧 metadata 的 `market_sources` 聚合状态为 `ok`，新 metadata 按 KPL 与矩阵各自的 `capture_units` 状态筛选。2026-12-02 整体聚合状态虽为 `partial`，但本轮使用的 `kpl_up_down` 和 `plate_rotation_matrix` 单元各自为 `ok`，另一个单元的失败不污染这两个成功单元。其余 18 个目录的 raw 未载入本轮语义审查。

没有运行任何采集、补采或上游请求。KPL 同响应中没有可确认的业务日期，故只比较 `color` 与同一 `list` 下的 `bl`，不从目录日期继承 KPL `as_of_date`。矩阵日期只用作单元格坐标的一部分，不替代采集日期。

逐批路径、阶段、单元状态及 raw/meta 哈希见[批次审计表](../research/20261208_market_sources_color_batch_audit.csv)；完整矩阵单元格观察见[矩阵颜色明细](../research/20261208_market_sources_plate_color_cells.csv)。裁决过程、代码路径、公开资料限制和状态变更见[颜色路径裁决](../adjudications/20261208_market_sources_color_paths.md)。公开官方资料只概述开盘啦市场情绪模块，未提供 `MoodNumCount.list.color` 的键级 schema；非官方接口样例仅作为旁证，不能取代项目当前版本的逐批实证。

此前 2026-12-07 盘中 TDX 取数与 Push2Delay 探测的时点偏差及撤回处理，见[第 95 轮时点复核](20261208_capture_timing_evidence_review_round95.md)和[第 103 轮证据资格审计](20261208_unknown_field_rotation_round103.md)；相关盘中材料不进入本轮样本或裁决。

## 数量与版本

- 默认待破解字段：354 → **353**。
- 注册表路径：2,953 → 2,956；其中新增两条经验核验路径和一条项目派生路径，旧裸路径保留作历史审计。
- 当前版本：**17.8.84**。
- 本轮没有采集器代码变化；已更新主字典、待破解视图、来源参考、裁决记录和变更日志。

## 验收

- `scripts/refresh_field_registry_projection.py --check`：通过，2,956 条来源路径与 2,008 条聚合视图一致。
- 定向注册表回归 `test_capture_evidence_preserves_adjudicated_status_and_traceability`：1 passed；新增两条已验证颜色路径和一条派生 Top 路径的状态、证据哈希及捕获来源已纳入断言。
- 首次完整离线验收发现该回归仍期望 74 条采集证据，实际因本轮新增三条路径变为 77 条；更新了数量及精确路径状态断言后重跑。
- `scripts/run_offline_checks.ps1`：通过。Python 语法 322 个文件、mypy 297 个源文件、Black 303 个文件、AxData 摘要、数据访问、字典同步、canonical contract、注册表双重 parity 均通过；离线测试 **1,858 passed、1 skipped、52 deselected、12 subtests passed**（605.80 秒）。
- `git diff --check` 与注册表 projection 检查通过。本轮只提交本地，不推送远端。
