# 主字段字典复核（2026-12-09）

基线 `7c1d5fa1`。复核对象是逐源注册表中具有 `verified` 状态的全部 2,121 条记录，而非按短码合并的字段数。没有实时采集、补采、刷新缓存或推动远端分支。

本文是元数据与证据引用筛查，不是 2,121 条逐项独立数据复验。后续查验以[原始数据和公开来源复验台账](field_verification/research/20261209_verified_revalidation/ledger.csv)及[第 1 批证据](field_verification/research/20261209_verified_revalidation/batch01_zhb_finance.md)为准。

## 覆盖范围和证据强度

- 全量逐行筛查规范名、释义、单位、含义/单位的冲突、当前状态、活动裁决和引用；目标为当前身份和完整路径。基线有 155 条语义元数据问题、154 条含义为空或占位、24 条缺少规范名，三项不是可相加的独立集合；生成清单共列 165 条。规范名缺失本身不阻止成为锚点。[实时生成的逐项清单](field_metadata_gaps.md)
- 对六类实证、公开资料和来源契约的 1,405 条记录核对活动引用，1,283 处决定文件和 1,083 处证据文件引用均能定位（同文件可能重复）。有明确活动裁决且包含直接元数据快照的记录未见直接冲突。证据存在、哈希相符和语义正确是三件不同的事；没有声称对每条记录重新取样或逐项独立证明。优先对可疑字段回看原始列和适配器，并用同日来源、公开报表或官方标签复核。
- 活动状态中，9 条沿用单源历史登记，其中仍有腾讯的待破解、恒空或恒零项，以及容器；这不能读成九项新业务定义。6 条缺少状态来由的记录也未自动撤销。保留原状态和各自证据，只纠正能证实的精确路径。

## 本次纠正

| 来源和完整路径 | 更正 |
|:--|:--|
| 新浪 `[12]` | 单个「买二档委托数量」槽，单位股；旧注把买二至买五的价量组写进了单值字段。640 条结构样本、606 条日期和报价可对齐的尺度核对支持更正。 |
| ZHB `stat.pre_receive_zj`、`stat.other_qy_jzc` | 分别是合同负债、其他权益工具，单位万元，而非历史名称暗示的项目或元。兼容键直接投影原列 [25]、[34]，原始数值不变。 |
| ZHB `[14]`、`stat.net_profit_kcf` | 归母扣非净利润，单位万元；支持样本为前三季度累计，不写成当季。 |
| ZHB `[16]`、`stat.rd_input_fee` | 合并利润表研发费用，单位万元；不泛写为总研发投入。 |

详见[新浪盘口实证](field_verification/adjudications/20261209_sina_buy2_quantity_review.md)及[ZHB 列位、别名和报表核对](field_verification/adjudications/20261209_zhb_alias_metadata_review.md)。未把异源行情对应值登记为等价映射，未改采集数值或已有返回键。

## 其余风险与边界

- 已把三类运行注释与已证实的来源口径区分开写。东财 `clist/get` 的 `f184` 是主力净占比，不是换手率，旧输出键仍叫 `turnover`（[板块资金流](../stock_common/sc_datasource/_eastmoney.py#L974)与[板块成分](../stock_common/sc_datasource/_industry.py#L921)）；`push2delay ulist.np/get` 的 `f55` 是流动负债，不同于 `stock/get` 的同号每股收益，[批量报价函数](../stock_common/sc_datasource/_eastmoney.py#L223)的旧输出键仍叫 `eps`。本次属于字段字典及注释复核，不改变运行时兼容输出；这些旧键不要用于换手率或每股收益计算，替换需先核对消费者和契约。
- ELTDX 分支下，旧兼容键 `changqifuzhai` 接收的是少数股东权益（千元转角），不能当作长期负债。聚合的 TDX 旧字段与独立原生后端契约不能仅凭此作全局改名；已标注分支边界，未改其它分支。[ELTDX 原值裁决](field_verification/adjudications/20261109_eltdx_chang_qi_fu_zhai.md)
- ZHB-tipinfo 的 `shareholder_change_date`、`shareholder_change_shares_wan` 及对应的两条 `tipinfo.*` 路径共用[一份旧证据](field_verification/zhb_tipinfo_shareholder_change_adjudication_20261108.md)的指纹 `071bd85a…`。现有文件与能定位的 Git 版本未复原该指纹；这是来源版本追溯问题，并不是数值反证。保留历史指纹，不直接覆写或降级。
- 历史原文 `field_source_reference.md` 继续保留；精简的是生成的 `field_dict.md` 入口，不删除逐源记录、历史正文、分字典或裁决。入口区分历史登记与日常口径，不再重复显示长历史章节标题，修正锚点说明及表格转义。
