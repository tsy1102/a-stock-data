# 未知字段轮动第 108 轮：暂缓恒空的 ZHB-tipinfo 字段

## 本轮结论

- `ZHB-tipinfo::[17]`、`ZHB-tipinfo::[18]` 在当前保留期归档内没有非空观测，无法从值形态、变化或日期推断业务语义。
- 两条逐源记录均保持 `unverified`。主字典现在将它们标成“业务语义未知（保留期样本恒空，低信息暂缓）”，不再把 `[18]` 的旧描述“恒空占位符”当成字段含义。
- 按项目低信息规则，两列暂不参与常规碰撞和猜义；合格的新 ZHB 归档中出现非空值后，再恢复分析。该处理是暂缓，不是定案、证伪或永久退役。
- 通达信官方帮助对 `DYNAINFO(17/18)` 的定义属于即时行情公式函数，不是 `tipinfo.dat` 的列契约，编号相同不能移作本字段证据：[官方函数列表](https://help.tdx.com.cn/gspt/docs/markdown/redword/functionlist.html)。本轮公开检索没有找到能把这两个 `tipinfo.dat` 列号直接映射到官方字段名的契约。

## 样本与时点资格

- 仅使用留存的 `cache/zhb/zhb_YYYYMMDD.zip` 历史归档；ZHB 数据日按文件名认定，并按 `MIN_CAPTURE_DATE=2026-10-15` 排除边界前样本。
- 35 个归档共 197,966 行，均为 22 列结构；`[17]` 和 `[18]` 的非空数均为 0。归档 SHA-256、成员 SHA-256 和计数与逐包清单 35/35 一致，详见[结构化审计](20261208_zhb_tipinfo_17_18_retained_audit.json)及[逐包清单](20261208_zhb_tipinfo_17_18_retained_manifest.csv)。
- 本轮未运行采集或补采，未请求行情/健康探测端点，也未使用盘前、盘中或非交易时点的响应进行碰撞。公开资料搜索仅用于字段契约检索。
- 先前误发的盘中 TDX 与 Push2Delay 请求及撤回处理已记录在[第 95 轮时点复核](20261208_capture_timing_evidence_review_round95.md)和[第 103 轮证据资格审计](20261208_unknown_field_rotation_round103.md)。盘中取数时间不会因为请求的历史截止日期而变成盘后样本；相关缓存和依赖其作出的裁决已撤回，本轮不恢复。

## 数量、版本与验收

- 日常待破解字段：**352 → 352**。其中本轮将 2 条恒空字段列为低信息暂缓；它们仍是未知字段，不计作破解成果。
- 主字典版本：**17.8.85 → 17.8.86**。
- 注册表逐源状态保持 `unverified`；生成的未知字段视图继续列出这两条路径，并显示低信息暂缓备注。
- `refresh_field_registry_projection.py --check`、`gen_field_dict.py --check`、`registry_parity.py`、`verify_sync_check.py`：通过；生成视图与主字典一致。
- `scripts/run_offline_checks.ps1`：通过。Python 语法 322 个文件、mypy 297 个源文件、Black 303 个文件、数据访问/字典同步/canonical contract/registry parity 均通过；离线测试 **1,859 passed、1 skipped、52 deselected、12 subtests passed**（598.79 秒）。没有项目包构建目标（`pyproject.toml` 未声明 `[build-system]`）。
- 字段×源投影为 2,134 个字段、2,397 条记录；生成器将 sidecar 基线同步到 2,134，字段矩阵及其验收基线已一致。
- `git diff --check`：通过。
- 仅提交本地仓库，不推送远端。
