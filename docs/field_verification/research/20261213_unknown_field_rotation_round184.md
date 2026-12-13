# 未知字段轮转第 184 轮：东财 IPO 低信息路径轮转

日期：2026-12-13。基线版本：17.9.54；本轮版本：17.9.55。本轮不对字段语义定案，而是按项目低信息规则，筛出目前没有区分力的东财 IPO 字段，避免重复碰撞。

## 样本范围与日期资格

按 [`capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE=2026-10-15`，枚举保留边界之后的31个 `raw_event_dc.json` 采集目录。逐目录清单记录了 raw 文件 SHA-256、`meta.run_datetime`、`meta.data_date`、`capture_market_phase`、event_dc 汇总状态和 `as_of_date`。event_dc 子数组没有单独的来源实际日期；目录名和 `meta.data_date` 不作为该 IPO 数组的业务数据日期，也不被当成独立来源日期。

31个目录里有5个盘中阶段采集目录，已按运行卡排除；仅用盘后（closed）、盘前（pre_open）和非交易日样本。合格的26个目录共含500条 `ipo_calendar` 记录。30个目录各有20条记录，最早的 `20261015` 目录中该数组为0条。

`20261015` 的 `meta.json` 显示运行于16:24:54、阶段 closed，event_dc 汇总状态为 `ok` 且 `n_received=20`，但该批次没有 IPO 记录，且没有子接口级状态或 `as_of_date`。因此不能仅凭总状态断言 IPO 子接口成功，也不能判断此空数组是有效无结果还是静默漏项。它没有可供逐字段计数的记录，已从500条行样本中排除；这不是500条记录内的字段路径缺失。当前接口无法重建该历史采集时点，本轮没有补采，也没有覆盖历史目录。

## 低信息路径审计

对注册表中38条东财 IPO 未知路径逐条检查合格样本。38条路径均在500/500条记录中存在。按全历史取值分布，29条目前没有可区分的值，写入 [`collision_target_reviews.json`](../collision_target_reviews.json) 作为 `deferred`，状态仍是 `unverified`；它们不是已释义或已退出未知字典的字段。分类如下：

| 观察情况 | 数量 | 完整路径末级字段 |
|:--|--:|:--|
| 全部为 null | 14 | `BVPS`、`CONTINUOUS_ONEWORD_NUM`、`FREEZE_FUND`、`INDUSTRY_CODE`、`NETFLOWIN`、`NEWEST_PRICE`、`OFFFLINE_INITIAL_MULTIPLE`、`OFFFLINE_INITIAL_MULTIPLE_BJ`、`OFFLINE_PLACING_UPPER`、`ORIG_TRANSFER_NUM`、`PREDICT_ONFUND_UPPER`、`REGISTERED_TYPE`、`START_DATE`、`SUSPENSION_STATE` |
| 全部为零 | 6 | `IS_1YEAR`、`IS_1YEAR_APPLY`、`IS_CALENDAR_DATA`、`IS_PROFIT`、`IS_REGISTRATION_NEW`、`IS_UNOPEN` |
| 全部为同一非零值或同一类别 | 8 | `CONTINUOUS_1WORD_PX`、`CONTINUOUS_N1WORD_NUM`、`ISSUE_STATE`、`IS_VALID`、`MARKET_TYPE`、`MARKET_TYPE_NEW`、`STAR_SIGN`、`TYPE` |
| 仅见零和空值 | 1 | `OPEN_CHANGERATE`：497条为0，3条为 null，没有非零值 |

其余9条存在变化，仍留在破解轮转：`APPLY_DATE_NUM`、`BOARD_CODE`、`CURRENT_ONEWORD_NUM`、`KB_TRADE_DATE`、`MARKET`、`ORG_CODE`、`PE_TTM`、`SECURITY_INNER_CODE`、`SECURITY_NAME_FULL`。历史样本显示 `CURRENT_ONEWORD_NUM` 有497个零值和3个8210值，因此不因单日恒零而搁置。未对8210的含义作任何推断。

逐字段统计及取值频次见[低信息审计表](20261213_eventdc_ipo_low_information_round184.csv)，SHA-256：`0a9c2d5c2b61677abcc416b6cbb4041166c323798a29e37ef2ff901deb9d911e`。逐目录原始文件、运行阶段、日期元数据、行数和摘要见[raw 清单](20261213_eventdc_ipo_raw_manifest_round184.csv)，SHA-256：`5bee095debe44d09d7e971e4fd328a5a8a5355a626d7af54784a87d908ecd5ae`。

## 裁决边界与补采

所有29条字段路径都在合格样本中存在，未发现需要补采才能继续分析的字段缺口。本轮没有运行采集或补采，也没有使用盘中样本。新采集不会自动更新本轮审计：后续若新增合格样本，应重建完整原始清单和字段分布审计、核验精确路径/采集阶段/来源日期，并更新对应证据哈希；台账检测到哈希变化会自动重新开放目标。恒值仅表示当前样本缺少区分力，不表示字段永久无意义。其余9条有变化的字段继续按目标轮转。

本轮未知字段总数仍为350，东财 IPO 未知路径仍为38；变化仅是29条低信息目标移入证据绑定的暂缓台账。没有改写字段注册表或主字典释义。

## 验收与版本

目标审查模块回归通过（18 passed）。完整离线检查通过：语法337个文件、mypy 306个源文件、Black 318个文件（0项需格式化）；同步与 canonical contract、注册表双重 parity 均通过；离线测试1,988 passed、1 skipped、52 deselected、12 subtests passed（780.17秒）。本轮版本由 `17.9.54` 升至 `17.9.55`，仅作本地提交，不推送远端。
