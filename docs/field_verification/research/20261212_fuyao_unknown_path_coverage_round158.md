# 未知字段轮转第 158 轮：补齐 Fuyao 竞价基准来源日期并轮转无证据目标

日期：2026-12-12。基线版本：`17.9.28`。复核时 `master` 工作区干净，HEAD 为 `e382a93e`（第 157 轮），本地相对 `origin/master` ahead 37；本轮不抓取、不补采、不推送。只读取 2026-10-15 起的保留样本。

## 结论

1. 修复 `fuyao.short_term_benchmark` 的来源日期记录：官方响应 `data.date` 是最终查询日期；请求显式传入目标交易日。适配器新增保留完整响应信封的函数，旧列表接口保持兼容。采集器仍将 `market.short_term_benchmark` 写成原有 `item[]`，仅在官方响应 `code == 0` 且 `data.date` 与请求交易日完全相等时，把该日期记入此单元的 `source_as_of_date`。日期缺失、格式不符或不一致时不授予来源日期资格。
2. Fuyao 18 个未知路径在 32 个成功来源日期批次的完整 raw JSON 中均无同名对象键或精确标量值。公开接口文档也没有为这些未限定路径提供可唯一对应的契约；其中快照与历史 K 线明确使用 `open_price`、`high_price`、`low_price`，不能据此将含义移给裸 `open`、`high`、`low`。不作 `not_field` 或语义定案，18 项均转为有证据和重开条件的暂缓状态。
3. `date` 不能统一赋义。官方文档中的日期按端点分别表示交易日序列日期、竞价基准最终查询日期、历史热股查询自然日等；裸登记 `同花顺-fuyao::date` 不带端点身份，不能继承其中任一释义。本次修复只将竞价基准响应日期写入该接口单元的来源日期元数据，不为其他 Fuyao 路径推断日期。
4. 本轮没有修改主字典或字段注册表，未知队列仍为 311 项。除明确记载为 `source_as_of_date` 的来源日期元数据外，不新增业务字段、不创建跨源映射。

## 样本和审计

审计范围为 2026-10-15 至 2026-12-08 的 32 个 `raw_fuyao.json` 批次，共 640 条股票记录。32 批来源状态均为 `ok`，目录数据日与 `meta.data_date` 一致，市场阶段均为 `closed`，Fuyao `as_of_date` 均对应目录数据日。31 批 `n_error` 为 0；1 批历史元数据未记录 `n_error`，因此不把空值按 0 计。

以待破解分区中精确筛出的 18 个 Fuyao 身份为清单，对每批完整 raw JSON 递归扫描全部对象键和标量值，合计审查 576 个“字段 × 批次”组合：精确键命中 0，精确标量值命中 0。逐批数据日、时段、来源状态、命中数及 raw/meta SHA-256 见[路径覆盖审计 CSV](20261212_fuyao_unknown_path_coverage_round158.csv)。零命中只说明现行采集路径中没有这些精确身份，不证明其他未采集、内部或历史接口不存在同名字段。

在最近 14 个具有接口级审计元数据的 Fuyao 批次中，`fuyao.short_term_benchmark` 均成功调用，显式请求日期与目录数据日一致，但该单元的 `source_as_of_date` 均为空。其余 18 个较早批次没有该接口级审计记录，不推断当时是否调用或响应内容。根因是旧适配器调用 `_items()` 后只返回 `data.item[]`，丢弃了信封中的 `data.date`；采集元数据目录也未声明该接口的日期契约。

## 官方契约核对

截至本轮在线核验的[同花顺 Fuyao 完整 API 文档](https://fuyao.aicubes.cn/llms-full.txt)：

- `GET /api/a-share/auction/short-term-benchmark` 的请求参数 `date` 是查询日期，响应 `data.date` 是“最终查询日期”，`data.date_ms` 是该日期上海时区零点毫秒戳。项目明确传入 `td.isoformat()`；因此只有响应日期与请求目标交易日完全一致时，才将它作为该接口明细的日期见证。
- 官方文档将 `data.timestamp` 定义为接口响应组装时间；本轮没有用它作为数据日期。
- 行情快照和历史 K 线公开字段名为 `open_price`、`high_price`、`low_price`，并非裸 `open`、`high`、`low`。
- 文档列出的主力资金接口当前仅面向同花顺 AI 客户端、暂未开放外部接入；未找到本轮其余未知字段的精确公开响应字段表。由此只能暂缓继续猜测，不能将它们判为非字段。

## 代码处置

- `stock_common.sc_fuyao.get_fuyao_auction_benchmark_envelope()` 保留完整响应；既有 `get_fuyao_auction_benchmark()` 仍返回列表，保持旧调用契约。
- `collect_fuyao()` 继续写入原有 `market.short_term_benchmark` 列表，并按 `data.date == requested_data_date` 校验后只更新对应 `fuyao.short_term_benchmark` 的来源日期元数据。不会改写全局 Fuyao `as_of_date`，也不会把日期传播给其他 Fuyao 接口或字段。
- `capture_catalog.py` 将该接口日期契约明确登记。加入匹配、日期不符、非法日期、缺失日期和适配器异常的离线覆盖；异常仍以 `__error__` 保存在单元 raw 路径，不能被空列表掩盖。
- 本轮没有改碰撞器日期解析。单元级日期只进入 `meta.capture_units` 的接口审计；它不会自动覆盖 `meta.sources.fuyao.as_of_date`、回填旧样本或单独放行历史碰撞。若未来将此证据接入碰撞，须按该接口的 output path 单独限定。
- 18 个未知身份登记到 `collision_target_reviews.json` 暂缓；只有拿到精确端点/完整路径契约，或保留期 raw 中出现精确字段键并能确定路由时才重开。`date` 还须区分具体端点；`open/high/low` 还须证明裸路径的实际来源，不能从 `*_price` 自动继承含义。

历史 raw 和旧 `meta.json` 不回写；没有从运行日期或目录名伪造旧样本来源日期。后续真实采集才会产生修复后的接口日期元数据。
