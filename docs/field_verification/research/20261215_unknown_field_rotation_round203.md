# 未知字段轮转第 203 轮：恢复 KPH 子接口路线证据

日期：2026-12-15。基线版本：17.9.73；本轮版本：17.9.74。数据仅来自保留期内采集档案；未在盘中补采，未将 KPL、同花顺或东财数据并入 KPH 比较。

## 结论

本轮修复了 KPH `get_zttt` 子接口在碰撞流程中的两项证据路由问题：原始数据日期来自已审定的 `limit_time` Unix 秒，但其来源标记 `record.limit_time_unix_seconds` 未列为确认日期；同时，复合来源碰撞层剥掉 `kph_limit_ladder` 路径，导致该路线被 `market_sources` 的未确认复合身份遮蔽。现在路线关系审阅使用独立别名 `kph_get_zttt`，沿用已确认的 KPH 来源族；主碰撞字段身份、注册表和字段语义均未改变。

全历史比较没有证明两条 KPH 路线可相互替代，也没有产生字段定案。KPH 项目历史接口与 `get_zttt` 在保留样本中有大量同股同日数据，但路径覆盖、同名值和异名值均有差异。继续保留两条路线，不自动停采；KPH 未知字段仍按原条件暂缓。

## 采集时点与样本资格

2026-12-15 00:38（北京时间）运行的采集对应最近已完成交易日 2026-12-14。`kph` 的 `as_of_date=2026-12-14`、状态 `ok`、44 行；`market_sources` 为 `partial`，其中 `kph_limit_ladder` 返回 50 行。逐行按已验证的 Unix 秒 `limit_time` 转成北京时间后，仅使用事件日为 2026-12-14 的记录；这些记录与同日 KPH 历史逐股配对 44 行。此 44 行中 `amount == market_cap` 为 44/44，`amount == turnover` 为 0/44，`plate_amount == turnover` 为 11/44。单日全等只是路线线索，不能覆盖多日反例或说明字段含义。

ZHB 在这次 08:00 前的运行中未采到；它没有参与本轮 KPH 判断，也没有为此在盘中补采。若后续破解确实需要该交易日 ZHB 样本，只在其可用的盘前时段或盘后补采，并重新核实来源实际数据日。

## 全历史 KPH 路线比较

碰撞窗口加载 37 个有效交易日、1441 个字段和 2,309,663 条样本值。新增路线关系行对齐 11 个来源数据日、781 只证券；此前 3009 个同键样本因 KPH 时间戳来源标记未获日期资格而被跳过，修复后该项为 0。

| 对比路径 | 精确匹配 / 可比样本 | 失配 | 解释边界 |
|:--|--:|--:|:--|
| `name` ↔ `name` | 1003/1003 | 0 | 两路线共同覆盖范围内名称一致；并不证明完整覆盖相同 |
| `limit_time` ↔ `limit_time` | 1001/1003 | 2 | 两个差异各 59 秒；单位仍为已定案的 Unix 秒，首次/末次封板口径未定 |
| `limit_count` ↔ `limit_count` | 917/1003 | 86 | 同名字段也有系统性失配，不符合完整替代条件 |
| `market_cap` ↔ `amount` | 211/1003 | 792 | 不能据单日 44/44 全等定为市值或成交额 |
| `turnover` ↔ `plate_amount` | 122/1003 | 881 | 不支持将该异名路径视为等价字段 |
| `reason` ↔ `plate_name` | 994/1003 | 9 | 高重合但有反例，仍是路线候选 |
| `industry_id` ↔ `plate_code` | 994/1003 | 9 | 高重合但有反例，仍是路线候选 |
| `industry_limit_up_count` ↔ `plate_limit_up_count` | 929/1003 | 74 | 不等价 |

KPH 项目历史路线有 15 个字段路径，`get_zttt` 有 11 个；共同同名路径 3 个，双方各有独有路径（12 与 8）。5 组异名值候选没有一组达到强匹配门槛。以上结果只说明已采样范围的重叠和差异，不推断官方字段释义、完整接口覆盖或未来可删除关系。

## 字段裁决与目标队列

- `开盘红::market_cap` 保持 `unverified/deferred`。第 203 轮同族比较得到的 `market_cap ↔ amount` 为 211/1003 精确，其余 792 组失配；没有 KPH 第一方精确索引定义，也没有可绑定的官方页面市值值，原重开条件未满足。
- `Levistock历史未归属::amount` 仍无法映射到 `get_zttt`：旧身份没有方法名、endpoint 或原始采集路径。不得因字段同名将它迁入 KPH。
- 主字典语义未变；完整注册表未验证身份 451 条，活动破解目标 0 条。本轮未新建字段映射、未重开目标、未对其他来源定案。
- 参考仓库摘要记录 AxData 的 `kph_limit_ladder` 请求成功，但 `target_stock_count=0` 且没有逐股样本；它不能作为本轮字段对照。Levistock 与 AxData 文档对槽位的标签都属于二手客户端说明，不能取代 KPH 第一方字段定义。

## 依据与复核

- `limit_time` 的字段和 Unix 秒单位依据：[2026-11-19 KPH 来源内裁决](../adjudications/20261119_kph_get_zttt_limit_time_empirical.md)。该证据规定行日期必须由时间戳推得，请求日期不代替响应日期。
- KPH 全历史碰撞输出：[路线关系报告](../20261215/round203_routeview2/20261215_collision_report.md)。其中仅增加 KPH 同族路线关系行；主攻目标仍为 0，L1/L1-C/L4 候选均为 0。
- 采集验证：[Levistock 逐日验证](../20261214/levistock_validation.json)；参考接口摘要：[AxData/efinance 采样摘要](../20261214/reference_repository_capture_summary.json)。原始数据及压缩采样包保留在本机，不纳入本轮 Git 提交。
- 上游参考：[Levistock `get_zttt` 槽位说明](https://github.com/fleetinglife/levistock)、[AxData `kph_limit_ladder` 接口文档](https://electkismet.github.io/AxData/interfaces/kph_limit_ladder.html)。开盘红[产品说明页](https://www.kaipanhong.com/article/40387)说明“涨停天梯”产品语境，但未提供可绑定本项目索引的字段契约。
- 代码回归：KPH 时间戳归日、KPH 路线别名/同族过滤和日期资格 4 项针对性测试通过。完整离线验收由本轮最终汇报给出。
