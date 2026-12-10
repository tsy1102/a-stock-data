# 未知字段轮转第 134 轮（2026-12-10）

## 本轮目标与范围

延续第 133 轮的 KPL 历史身份审查，利用保留期采集 raw、来源元数据、当前采集器路径与 AxData/KPL 公开接口资料，筛选有明确路径证据且能解除错误候选的字段。本轮只做路径身份裁决；没有采集数据，也没有把盘前或盘中值用于盘后碰撞。

审计日期范围为 2026-10-15 至 2026-12-08。49 个日期目录中有 32 个包含本轮检查的 raw 文件；96 份 raw/meta 来源归档里，94 份满足 `source_status=ok` 且 `data_market_phase=closed`，另 2 份 market_sources 归档为 `partial` 并排除。32 份有 raw 的目录均有 `meta.json`，且 `meta.data_date` 与目录日期相同。盘前、盘中及非交易日运行产生的归档只用于结构路径审计，不用于比较数据值或推断来源数据日。

## 裁决

六条未限定的旧身份 `开盘啦(kpl)::color`、`errcode`、`info`、`status`、`turnover`、`value` 均设为 `disproved / retired_legacy_path`。它们是历史兼容标签，不能代表唯一、当前的 KPL 业务字段路径；本轮没有新增语义释义。

- `color`、`errcode`、`info` 分别在多个 KPL 接口响应路径出现；`value` 同时出现在板块轮动矩阵及其采集器生成的 Top 投影。不得从裸叶名挑选唯一端点。
- `status` 实际对应项目生成的 KPH 探测状态和 CLS 响应字段，没有唯一 KPL 业务路径。
- `turnover` 在保留期成功样本中只出现在独立 `raw_kph.json` 的 KPH 个股路径；未发现 KPL 或 `market_sources` 成功 raw 中有对应路径。KPH 值不迁移给 KPL。
- 没有修改 `市场源(market_sources)`、KPH、CLS、板块矩阵等精确路径的既有状态和释义；不新增别名或 `mappings`。

路径与逐文件哈希见[路径审计表](20261210_kpl_legacy_field_path_audit.csv)和[归档清单](20261210_kpl_legacy_field_archive_manifest.csv)。裁决说明、路径表 SHA-256、公开资料边界与路径拆分见[第 134 轮裁决](../adjudications/20261210_kpl_unqualified_legacy_paths.md)。

## 队列变化

- 日常来源路径 2,823 条；`unverified` 从 322 降至 316，`candidate` 0、`conflict` 0、`disproved` 从 404 增至 410。
- 注册表共 2,967 条逐源路径；另有 137 条 verified 路径的语义/单位元数据缺口和 144 条历史路径，仍按独立视图统计。
- KPL 六条旧身份退出默认破解队列，但不算六条新释义定案；本轮没有主字典语义新增。

## 验收

- `scripts/refresh_field_registry_projection.py --apply`、`scripts/gen_field_dict.py` 与注册表双重 parity：通过。基线为 `2189/2801/359`，候选待核 19 条均列入未知字段队列，source-contract、经验语义、网页裁决、路径增补与范围闸门全部通过。
- `scripts/run_offline_checks.ps1`：通过。语法 336 个文件；mypy 305 个源文件无问题；Black 检查 317 个文件且无需格式化；数据访问、字典同步、canonical contract、注册表 parity 均通过。
- 离线测试：1,944 passed、1 skipped、52 deselected、12 subtests passed；耗时 564.63 秒，无失败。真实联网测试按配置未运行。
- `git diff --check`：待执行最终暂存复核。

本轮形成一个本地提交，不推送远端。
