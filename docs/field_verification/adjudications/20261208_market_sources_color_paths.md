# `market_sources` 的 `color` 完整路径与语义裁决

## 裁决范围

只处理 `市场源(market_sources)` 的历史未限定叶名 `color` 及盘后归档中可复核的完整路径。不开采集、不补采、不请求上游接口；没有使用盘前、盘中、非交易日或来源失败的 raw。也不修改 `开盘啦(kpl)::color` 或其他来源的同名字段。

样本范围沿用[第 105 轮保留期路径清单](../research/20261208_market_sources_path_inventory.csv)，该清单从 `MIN_CAPTURE_DATE=2026-10-15` 后的 31 个归档目录中筛出 13 个合格盘后样本。本轮逐项重验这 13 份 raw/meta 哈希、目录与 `meta.data_date`、实际 `capture_market_phase=closed`，以及对应采集单元的成功状态。旧版 metadata 以 `sources.market_sources.status=ok` 核验；新格式按 `capture_units.market_sources.kpl_up_down` 与 `capture_units.market_sources.plate_rotation_matrix` 的单元状态核验。2026-12-02 的聚合 `market_sources` 状态为 `partial`，原因是另一个 `kpl_plate_strength` 单元失败；本轮使用的 KPL 涨跌家数和板块矩阵两个单元各自均为 `ok`，所以仅对这两个成功单元采用样本。其他 18 个目录的 raw 未载入本轮语义审查。

逐批实际路径和 SHA-256 见[批次审计表](../research/20261208_market_sources_color_batch_audit.csv)；矩阵单元逐行观察及其归档哈希见[矩阵颜色明细](../research/20261208_market_sources_plate_color_cells.csv)。本结论中的 KPL 比较只使用同一响应内的 `color` 与 `bl`，不为没有响应日期的 KPL 字段推断 `as_of_date`；矩阵比较只使用单元格内并列的 `value` 与 `color`，日期标签不被当作运行日或额外独立样本。

## 裁决

1. **退役歧义旧身份**：`市场源(market_sources)::color` 是历史未限定叶名。13 个合格盘后 raw 中未发现根路径 `color`；观察到三条不同完整路径，分别属于 KPL 原始响应、板块矩阵单元和项目 Top 投影。旧身份不指定唯一 canonical，标记为 `disproved / retired_legacy_path`，并退出默认破解。
2. **KPL 原始响应路径定案**：`市场源(market_sources)::kpl_up_down.__raw_response__.list.color` 是 KPL `MoodNumCount / MarketMood` 响应中的方向/颜色代码。项目固定请求版本 `VerSion=5.23.0.4`、`apiv=w44` 的 12 个保存有完整同响应 raw 的盘后批次中，`color=1` 的 8 批均有 `bl>0`，`color=2` 的 4 批均有 `bl<0`，12/12 一致、无反例。按来源内实证定为：**在项目当前固定请求版本和已观察值范围内，`1` 表示 `bl` 正向、`2` 表示 `bl` 负向；这是方向/颜色码，不是独立成交额指标。**未观察到 `bl=0` 或其他代码，不定义其映射；不外推至其他 API/App 版本。
3. **板块矩阵路径定案**：`市场源(market_sources)::plate_rotation_matrix.plates[].cells[].color` 是当前 `from=kaipan` 矩阵 HTML 中与 `value` 配对的显示颜色 token。解析器只从 `<span style='color:red|green'>` 提取该值。12 个有矩阵行的合格盘后 raw 共含 2,400 个单元格观察；去重后有 521 个“单元格日期×板块代码”坐标，其中 504 个为 `red` 且 `value>0`，17 个为 `green` 且 `value<0`，没有不符项。29 个重复坐标在后续归档中出现过不同数值，但颜色和正负方向均没有变化；重叠快照未按独立样本重复计数。结论仅说明该适配器路径中显示颜色对矩阵数值正负的作用，不定义强度公式或单位，也不确认该上游产品的来源族身份。
4. **Top 路径排除为项目派生值**：`市场源(market_sources)::plate_rotation_top[].color` 是项目为 Top10 输出从矩阵排名行 `cells[0].color` 复制的投影字段，不是独立上游响应字段。12 个有矩阵行的合格盘后批次共 120 个 Top 项，120/120 与对应矩阵第一格精确相同；按 `disproved / project_derived_capture_output` 退出默认破解。

以上三个精确身份分开管理，不创建映射，不将 KPL 原始响应与短线侠 HTML 矩阵跨源配对。`market_sources` 的来源身份及 `from=kaipan` 的上游身份状态保持未确认。

## 路径与实现核验

- `stock_common/sc_kpl.py::get_kpl_up_down()` 请求 `a=MoodNumCount`、`c=MarketMood`。`_include_raw_response()` 同时保留嵌套的 `__raw_response__.list.color` 和便于审计的 `raw_response:list.color` 展平副本。本次 13 个合格样本中有 12 个保存了这段完整响应；2026-10-15 归档没有保留完整 raw 响应，因此只从 KPL 语义分母排除，不将其解释为上游字段缺失。
- `stock_common/sc_plate_rot.py::get_plate_rotation_matrix()` 从 HTML 单元格解析 `color` 与 `value`；`scripts/capture_field_probe.py::collect_market_sources()` 构造 `plate_rotation_top` 时从每行 `cells[0]` 复制 `rank/code/name/value/color`。
- 三条实际 JSON 路径只见于上述 13 份合格盘后归档；历史扁平别名 `raw_response:list.color` 是同一 KPL 响应叶值的审计副本，不另登记为第四个来源字段。逐批实际路径清单显示旧根路径 `color` 在 13 份归档中均不存在。

## 公开资料与证据边界

- 开盘啦官方应用商店介绍将“市场情绪”概括为涨跌家数、涨停表现及市场量能变化，但没有公开 `MoodNumCount.list.color` 的键级释义或代码表。[小米应用商店的开盘啦应用介绍](https://app.mi.com/details?id=com.aiyu.kaipanla)
- 一份非官方的 KPL 接口整理记录了旧请求版本 `w43 / 5.22.0.2` 的 `MoodNumCount` 示例，其中 `color=1` 且 `bl=7.65`。它只作为“1 与正向 bl 同现”的辅助线索，不计入 12 个当前版本样本，也不视为官方契约；该旧样例本身另有成交额变化率公式不吻合的已记录矛盾。[第三方 KPL 接口样例](https://github.com/LowellLee/kpl/blob/master/KPL%E6%8E%A5%E5%8F%A3.md)
- 另一份公开 Postman 整理文档列出 `MoodNumCount / MarketMood` 请求，但没有字段响应 schema 或 `color` 定义。[第三方 KPL Postman 文档](https://github.com/zensu357/KPL-post/blob/main/%E5%BC%80%E7%9B%98%E5%95%A6API%E6%8E%A5%E5%8F%A3%E6%96%87%E6%A1%A3.md)

因此，KPL 结论是本项目当前固定请求版本下的来源内实证，不声称是官方发布的字段契约；矩阵颜色则是项目可复核的 HTML 显示语义。两者都不外推未观察的枚举值，也不证明两个产品同源或可替代。
