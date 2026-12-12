# 未知字段轮转第 163 轮：清理 market_sources 未限定根路径身份

日期：2026-12-12（周六）。基线版本：17.9.33；本轮版本：17.9.34。复核起始未知字段总数：311。

## 范围与结论

本轮只审查 `市场源(market_sources)::amplitude` 和 `市场源(market_sources)::sector` 两条精确注册身份。`market_sources` 在来源谱系中是多源聚合容器，不是独立提供方。两个路径的旧状态都因历史聚合信息而未验证，不能唯一归属到其中一个底层提供方。

按 `scripts/capture_retention.py` 的 2026-10-15 保留边界，扫描 32 个具有 `raw_market_sources.json` 的目录。32 份对应 `meta.data_date` 均与目录目标数据日相同；32 份 raw 和 meta 哈希各自唯一。按来源状态 `ok`、`n_error=0` 且目录/meta 日期一致筛选，29 份完整归档用于路径缺席结论。另排除 2026-10-19（缺少 `n_error`）、2026-10-26 和 2026-12-02（来源 partial）。

在 29 份完整响应树中，`amplitude` 和 `sector` 均没有根键，也没有出现在任何上游响应对象路径或 `__source_meta__` 路径中；32 份归档整体扫描也未观察到这两条根身份。逐批来源状态、运行阶段、日期一致性与 raw/meta SHA-256 见[审计清单](20261212_market_sources_legacy_root_paths_round163.csv)；结构计数见[机器审计摘要](20261212_market_sources_legacy_root_paths_audit_round163.json)。

这只是完整 code path 身份审计：不比较字段值、不推断数据日期、不将这些历史目录当作新的行情碰撞样本。历史归档含盘中阶段，本轮只读取其 JSON 键路径；没有启动采集、补采、健康检查或接口试探。

## 裁决

将且仅将 `市场源(market_sources)::amplitude` 与 `市场源(market_sources)::sector` 标为 `disproved / retired_legacy_path`，保留裁决前状态快照及原引用。其含义标注为旧的、未限定的聚合路径身份；不指定 `canonical`，不建立别名或映射，不将同名字段的语义迁移到 `market_sources`。

以下精确来源身份保持不变：`FTShare REST::amplitude`、`开盘啦(kpl_limit_up_detail)::amplitude`、`开盘啦(kpl_w8)::amplitude` 和 `东财-push2ex::sector`。这些是各自来源中的独立路径；本轮没有用它们为聚合身份定案。

主字典未知字段总数从 311 降至 **309**。这次减少来自清理两条无当前 raw 路径的旧身份，不代表新增两个业务字段语义破解。

## 证据文件

- [逐批 raw/meta 路径清单](20261212_market_sources_legacy_root_paths_round163.csv)
- [结构审计 JSON](20261212_market_sources_legacy_root_paths_audit_round163.json)
- [裁决记录](../adjudications/20261212_market_sources_legacy_root_paths.md)

## 验收

完整离线验收通过：

- 语法检查：336 个文件通过。
- mypy：305 个源码文件无类型错误。
- Black：317 个文件均符合格式，无格式修改。
- AxData 对照、数据访问闭环、字段同步、canonical contract 和 registry 双重 parity 均通过；数据访问闭环 HARD FAIL 0、WARN 0，字段同步 HARD FAIL 0、WARN 0。
- 离线测试：1973 passed、1 skipped、52 deselected、12 subtests passed；耗时 712.61 秒。
- `git diff --check` 通过。
