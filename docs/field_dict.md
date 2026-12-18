# 主字段字典

> 以 [逐源注册表](field_verification/field_registry.json) 为字段权威；按 `(source, 完整 code path)` 查定义、状态和证据，不按短码混用。本页由 `scripts/gen_field_dict.py` 生成。

## 权威顺序

1. [字段注册表](field_verification/field_registry.json)：当前定义、状态与证据；[来源谱系](field_verification/source_lineage.json)与[历史身份重分类](field_verification/source_identity_reclassifications.json)分别说明来源身份与旧记录归属。
2. [字段矩阵](field_matrix.md)、[待核队列](unknown_fields.md)和下列专题视图从注册表派生，不能反向覆盖逐源定义。
3. [历史正文](field_source_reference.md)保留历次原文和交叉引用。历史注释与当前裁决不一致时，以注册表及当前证据为准。

## 当前覆盖

- 来源身份与参考登记 38 项；逐源路径 3135 条：verified 2308、unverified 386、candidate 0、conflict 0、disproved 441（含历史登记，日常口径见待核队列）。
- [已验证字段元数据复核](field_metadata_gaps.md)：155 条有阻止作为锚点的语义缺口或冲突，其中 154 条释义为空或占位；另按维度统计 24 条缺规范名（可能重叠）。单独缺规范名不阻止作为锚点。
- [同码歧义复核](field_aggregate_review.md)供辨别跨来源同名、异义与疑似合并文本，不改变字段状态。
- [来源与仓库索引](source_repository_map.md)列出完整来源关系；下表只列有分字典的来源。

## 状态与锚点规则

- `verified` 表示退出默认待核，不等于可作锚。普通锚须同时具备明确释义、无含义/单位冲突、已确认的来源独立性及精确运行路径。
- `unverified`、`candidate` 是默认候选；`conflict` 可复核但不能作锚；`disproved` 不进入默认队列。碰撞不自动定案。
- 官方契约可单独确认来源内定义；同一提供方内的强匹配按 `L1-C` 管理，不建立跨源证据或映射。详见[碰撞规则](field_verification/COLLISION_RULES.md)、[破解方法](field_verification/CRACKING_METHODOLOGY.md)和[人工定案流程](field_verification/ADJUDICATION_WORKFLOW.md)。
- AxData 是多提供方接口框架；Levistock 是客户端包装库；已退役的私有 FTShare 与其 REST 契约锚分开登记。包装层不自动算作独立数据源。

## 来源身份与框架参考索引

| 来源身份 | 登记性质 | 分字典 |
|:--|:--|:--|
| AxData | 多源框架参考（非独立来源） | [verify/axdata_verify.md](verify/axdata_verify.md) |
| TDX(双命名源) | 运行时来源身份（独立性按来源谱系判定） | [verify/tdx_func_fields.md](verify/tdx_func_fields.md) |
| ZHB-tdxstat | 运行时来源身份（独立性按来源谱系判定） | [verify/tdx_func_fields.md](verify/tdx_func_fields.md) |
| ZHB-tdxstat2 | 运行时来源身份（独立性按来源谱系判定） | [verify/tdx_func_fields.md](verify/tdx_func_fields.md) |
| ZHB-tipinfo | 运行时来源身份（独立性按来源谱系判定） | [verify/tdx_func_fields.md](verify/tdx_func_fields.md) |
| FTShare | 已退役的托管服务（仅保留历史证据） | [verify/ftshare_fields_mirror.md](verify/ftshare_fields_mirror.md) |
| Levistock历史未归属 | 历史未归属（不作来源锚） | [verify/levistock_field_verify.md](verify/levistock_field_verify.md) |
| 开盘红(Levistock适配) | 已映射提供方的接口组件 | [verify/levistock_field_verify.md](verify/levistock_field_verify.md) |
| 东财-push2(stock/get) | 运行时来源身份（独立性按来源谱系判定） | [verify/push2_verify.md](verify/push2_verify.md) |
| 东财-push2_full | 已停用的重复采集入口（历史身份；由 东财-push2(stock/get) 覆盖） | [verify/push2_verify.md](verify/push2_verify.md) |
| 东财-资金流(em_fund_flow) | 运行时来源身份（独立性按来源谱系判定） | [verify/push2_verify.md](verify/push2_verify.md) |
| 同花顺-fuyao | 运行时来源身份（独立性按来源谱系判定） | [verify/fuyao_api_full.md](verify/fuyao_api_full.md) |
| 开盘啦(kpl_limit_up_detail) | 运行时来源身份（独立性按来源谱系判定） | [verify/kph_kpl_history_verify.md](verify/kph_kpl_history_verify.md) |
| 开盘红 | 运行时来源身份（独立性按来源谱系判定） | [verify/kph_kpl_history_verify.md](verify/kph_kpl_history_verify.md) |
| 腾讯(qt.gtimg) | 运行时来源身份（独立性按来源谱系判定） | [verify/tencent_verify.md](verify/tencent_verify.md) |
| FTShare REST | 官方文档定义字段语义的契约锚（底层数据来源未确认） | [verify/ftshare_rest_contract.md](verify/ftshare_rest_contract.md) |

## 维护命令

```powershell
.\scripts\run_with_system_python.ps1 scripts\gen_field_dict.py
.\scripts\run_with_system_python.ps1 scripts\gen_field_matrix.py
.\scripts\run_with_system_python.ps1 scripts\verify_sync_check.py
.\scripts\run_with_system_python.ps1 scripts\registry_parity.py
.\scripts\run_with_system_python.ps1 scripts\refresh_field_registry_projection.py --check
```
