# scripts 工具索引

脚本参数以脚本的 --help、代码和[仓库规约](../AGENTS.md)为准。除非任务文档另有说明，项目 Python 命令通过 PowerShell 入口运行。

## 常用入口

从仓库根目录执行：

    .\scripts\run_with_system_python.ps1 scripts\capture_field_probe.py --help
    .\scripts\run_with_system_python.ps1 scripts\collide.py --help
    .\scripts\run_tests.ps1 -Mode skip_real
    .\scripts\run_offline_checks.ps1

run_with_system_python.ps1 选择 Python 3.12，并将临时文件指向仓库 .tmp/。每日采集和碰撞的具体顺序、时段及数据日期规则见 [DAILY_RUNBOOK.md](../docs/field_verification/DAILY_RUNBOOK.md)。

## 工作流工具

| 工具 | 用途 |
|:---|:---|
| capture_field_probe.py | 采集多源字段样本并保存 raw/meta；按每日运行卡授权和运行 |
| collide.py | 读取本地采集证据并生成碰撞报告 |
| query_collision_report.py | 校验并查询碰撞报告章节、来源和字段路径 |
| review_collision_candidates.py | 预览或记录候选人工复核结果 |
| apply_collision_adjudications.py | 预览裁决；仅显式应用时写入注册表并重生成视图 |

## 审计与维护工具

| 工具 | 用途 |
|:---|:---|
| registry_parity.py | 核对字段注册表、生成视图和历史来源基线 |
| audit_capture_unit_history.py | 审计采集单元的历史调用与输出证据 |
| check_em_health.py | 按其帮助说明执行受限的东财端点诊断 |
| run_offline_checks.ps1 | 完整离线静态检查和回归入口 |
| run_tests.ps1 | 定向或分区测试入口 |
| update_calendar.py | 检查民用日历覆盖；交易所休市安排核对后才延展项目日期表 |
| clean_cache.py | 按指定类别管理统一缓存 |
| upload_reports_to_gd.py | 补传本地报告到 Google Drive |

详细字段治理、网络和补采约束分别见字段验证文档、适配器及网络层；本索引不复述动态限流值、样本数量或每日源状态。

完整默认采集还会经 `scripts/reference_repository_capture.py` 逐接口采样 AxData 与固定 efinance 参考快照；逐股接口覆盖完整 20 股池，市场和动态依赖接口按自身参数范围取样。该任务会显著延长采集时间，结果单独压缩归档，仅供研究；`--only`、`--only-unit` 和 `--dry-run` 不运行这组额外请求。新参考原包默认不纳入 Git，摘要仍可跟踪；需要共享某批原包作证时按[证据存储清单](../docs/EVIDENCE_STORAGE.md)单独核验与批准。时段、限流和证据边界见[每日运行卡](../docs/field_verification/DAILY_RUNBOOK.md)。

新的交易日采集要求动态股票池日期匹配目标数据日；不匹配时须先加 `--refresh-pool`，刷新失败即停止。每个数据日首次采集的股票名单冻结在 `meta.json`，同日补采复用该名单。历史元数据缺少冻结名单时，股票池日期会单独标为未记录或过期，不能据此声称动态状态覆盖当前数据日。


### 日历更新先检查、再预览

从根目录运行。第一条检查已安装民用日历库的覆盖，第二条检查项目自身的交易日历范围；两者不能互相代替。

```powershell
./scripts/run_with_system_python.ps1 scripts/update_calendar.py --check
./scripts/run_with_system_python.ps1 stock_common/stock_calendar.py --check
```

民用节假日和补班不能直接确定交易所开休市。核实当年交易所休市公告后，先用 `scripts/update_calendar.py --through-year 2027 --dry-run` 预览差异；确认后才去掉 `--dry-run` 应用，必要时加 `--backup`。这里的年份是命令示例，不代表已核实 2027 年交易安排；超出核实范围不应把下一交易日当作确定结果。
