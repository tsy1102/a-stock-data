# A 股个股分析报告生成系统

> 当前版本以根目录 [VERSION](VERSION) 为准；近期变更见 [CHANGELOG.md](CHANGELOG.md)，完整逐项历史见 [详细变更归档](docs/CHANGELOG_ARCHIVE.md)。

本项目采集公开市场数据，生成 A 股短线、中线、长线、估值和市场状态报告，并提供独立的字段采集与离线碰撞工具。

## 能力

- 生成五类报告：短线、中线、长线、全市场估值和市场状态。
- 通过统一数据层及来源适配器获取行情、财务、事件和市场数据。
- 保存多源字段采集证据，并在本地进行候选碰撞和人工裁决。
- 可选上传报告至 Google Drive；本地报告生成不依赖云端上传。

## 快速开始

标准环境为 Windows、PowerShell 7（`pwsh`）和 Python 3.12；批处理启动器也需要 PowerShell 7。安装运行依赖后可生成本地报告：

    .\scripts\run_with_system_python.ps1 -m pip install -r requirements.txt
    .\scripts\run_with_system_python.ps1 main.py --sht 600519 --no-upload

开发依赖按需安装：

    .\scripts\run_with_system_python.ps1 -m pip install -r requirements-dev.txt

Google Drive 上传为可选功能。认证文件保存在本机 credentials 目录中，该目录不得提交到 Git。

## 报告命令

| 参数 | 报告 |
|:---|:---|
| --sht | 短线报告 |
| --med | 中线报告 |
| --lng | 长线报告 |
| --val | 全市场估值选股 |
| --mak | 市场状态与异动 |
| --all 代码... | 对指定股票生成所有适用的个股报告 |

常用示例：

    .\scripts\run_with_system_python.ps1 main.py --sht 600519 000858 --no-upload
    .\scripts\run_with_system_python.ps1 main.py --all 600519 --no-upload
    .\scripts\run_with_system_python.ps1 main.py --val --mak --no-upload

详细选项以 main.py --help 为准。旧参数 --ful 仅为兼容提示，不再生成报告。

### 新版研究报告

通过 `--research` 选择新版个股、策略和市场报告，可与原版对照。

```powershell
.\scripts\run_with_system_python.ps1 main.py --all 600519 --research --no-upload
.\scripts\run_with_system_python.ps1 main.py --val --mak --research --no-upload
```

新版正文先列结论和证据缺口，再列数据、日期和来源。指标公式和取数范围见[个股报告](docs/individual_research_reports.md)和[策略与市场报告](docs/market_research_reports.md)。

## 字段采集与碰撞

字段采集会联网并保存来源样本；碰撞分析读取本地证据，不代替人工裁决，也不自动修改主字典。日期、运行时段、补采及正式碰撞条件必须按[每日运行卡](docs/field_verification/DAILY_RUNBOOK.md)核实。新生成的完整参考采样原包默认只保存在本机，摘要可纳入版本管理，已有引用原件保留；见[证据存储清单](docs/EVIDENCE_STORAGE.md)。字段治理入口见[字段验证索引](docs/field_verification/README.md)。

## 文档入口

- [文档索引](docs/README.md)：按任务查找项目说明。
- [项目上下文](docs/PROJECT_CONTEXT.md)：任务路由和权威来源。
- [架构说明](docs/architecture.md)：模块边界与数据流。
- [脚本索引](scripts/README.md)：采集、碰撞、审计和维护工具。
- [测试说明](tests/README.md)：离线测试与验收入口。
- [Agent 规约](AGENTS.md)：仓库工作规则。

## 项目结构

| 路径 | 主要职责 |
|:---|:---|
| main.py、get_*_report.py | 命令分发及五类报告 |
| core/ | 统一数据层、缓存、TDX/ZHB 客户端和上传 |
| stock_common/ | 网络层、数据源适配器和报告共用模块 |
| scripts/ | 采集、碰撞、字段治理及维护工具 |
| docs/ | 架构、运行规约、字段字典和研究证据 |
| tests/ | 离线回归与明确标记的真实网络用例 |
| reports/、cache/、snapshots/ | 本机运行生成的数据，按仓库规则管理 |

## 开发与验收

完整离线检查入口：

    .\scripts\run_offline_checks.ps1

定向测试示例：

    .\scripts\run_tests.ps1 -Mode module -Path tests\core\test_core_routing.py

标准流程、临时目录和测试边界见 [AGENTS.md](AGENTS.md)。项目采用 MIT License。报告仅供研究使用，不构成投资建议。
