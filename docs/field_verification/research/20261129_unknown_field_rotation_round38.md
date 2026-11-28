# 未知字段轮动第 38 轮：开盘红 KPH `rise_dist` / `fall_dist`

## 采集状态与目标日期

2026-11-29 为周日。按本轮一次性授权，已先运行默认采集检查：最近已完成交易日为 2026-11-27，目标数据日为 11-27。该目录已有完整盘后采集，采集器幂等跳过完整来源请求；Eastmoney Push2 和 Ulist239 均为 20/20、0 缺失、0 错误。ZHB 未在 08:00 后重新请求，现有 ZHB 状态为 `ok`、`as_of_date=20261127`。没有需要补采的缺口；没有改变东财限流、路由或采集代码。采集核查详见[第 36 轮当日记录](20261129_unknown_field_rotation_round36.md)。

## 目标与证据范围

本轮审阅两条日常未知路径：`开盘红(Levistock适配)::rise_dist` 与 `::fall_dist`。两者是 KPH（开盘红）适配器输出，不能与 KPL（开盘啦）或 `市场源(market_sources)` 中的同名路径混为一谈。

按 `scripts/capture_retention.py::MIN_CAPTURE_DATE`，只使用 2026-10-15 之后 2026-10-23、11-04、11-17 三个留存 KPH 候选响应。未使用保留边界前 10-12 的样本。三个响应的请求日期不等于已确认的来源实际日期：KPH 响应未回显 `as_of_date`。本轮仅作每条响应内部的结构与总量核对，不据此建立日期锚或跨源日频碰撞。

## 字段映射与可定案范围

项目固定 `levistock==0.1.8`。固定适配器把 KPH 响应中的正向键 `1..10` 映射到 `rise_dist`，负向键 `-1..-10` 映射到 `fall_dist`，并将值转为整数。第三方 Levistock 0.1.8 文档把它们分别描述为各涨幅/跌幅区间股票数；该文档仅用于识别候选，不作为 KPH 官方契约。

同响应闭环结果如下，参与比较的 `rise_num`、`fall_num`、`zt`、`dt` 均是此前已完成来源内定案的 KPH 路径：

| 请求日期（不作来源日期声明） | `sum(rise_dist)+zt=rise_num` | `sum(fall_dist)+dt=fall_num` |
|---|---:|---:|
| 2026-10-23 | 4,442 + 84 = 4,526 | 900 + 7 = 907 |
| 2026-11-04 | 4,546 + 121 = 4,667 | 769 + 10 = 779 |
| 2026-11-17 | 1,289 + 37 = 1,326 | 4,042 + 77 = 4,119 |

两项关系均为 3/3 精确成立，六个映射值集合皆为非负整数。数值和已验证总数闭合，支持把两条精确 KPH 适配器路径分别定为上涨/下跌区间的股票计数映射。机器裁决没有建立 `mappings`。

## 保留的未知边界

- 未找到 KPH 官方键级 API 字典或区间边界。精确上下界、是否按涨跌幅百分点分箱、端点包含方式、ST/特殊证券口径、统计证券全集和统计时点仍未确认；主字典明确把结论限制为区间计数映射，没有把键值解释成具体百分比。
- KPH 不回显来源实际数据日；请求日、采集时间和目录目标数据日均不能替代 `as_of_date`。
- `市场源(market_sources)::rise_dist/fall_dist` 在保留 raw 中没有对应字段值，仍是两条独立 `unverified` 路径。KPL 是独立来源，未用于本轮推断。
- Chrome 清单确认官网快速入门标签页的 URL 与标题，但 CUA 绑定该页连续两次遇到 `Emulation.setFocusEmulationEnabled` 超时；未绕过安全层。公开网页搜索/读取工具观察到的官网内容和工具阻断均记录在[网页核验记录](../adjudications/public_web/20261129_kph_market_emotion_distribution.md)。网页记录未把其他工具的页面读取伪报为 Chrome 访问。

## 裁决、队列与验收

通过 `scripts/apply_collision_adjudications.py` 先预览、再显式应用[机器决定](../adjudications/20261129_kph_market_emotion_distribution.json)。主注册表与生成视图中仅更新两条精确 KPH 路径；没有修改采集逻辑、日期策略、缓存、来源谱系或其他来源的同名路径。

- 日常未验证路径：547 → 545。
- 全来源未验证路径：667 → 665。
- 全 registry 状态计数：unverified 667 → 665，verified 1,957 → 1,959；conflict 4、disproved 247 不变。

逐批区间值、总量和 raw SHA-256 见[审计表](20261129_kph_market_emotion_distribution_audit.csv)，SHA-256：`065775ddd7d11fc25469a58645b752558a34e42ab267a788f3439f39824700a2`。来源内裁决证据及哈希见[裁决正文](../adjudications/20261129_kph_market_emotion_distribution.md)。

完整离线验收结果、提交号及本地分支状态将在本轮提交前补记。按当前授权只本地提交，不推送远端。

完整离线验收：`.\scripts\run_offline_checks.ps1` 通过。Python 语法 302 个文件、mypy 279 个源文件、Black 285 个文件、数据访问闸门、文档同步、Canonical contract、registry dual parity 均通过；离线测试 `1715 passed, 1 skipped, 52 deselected, 12 subtests passed`（507.84 秒）。`git diff --check` 通过。验收中的 registry/parity 用例耗时较长，但最终无失败。

本轮本地提交后状态与提交号见 Git 历史；按用户要求未推送。
