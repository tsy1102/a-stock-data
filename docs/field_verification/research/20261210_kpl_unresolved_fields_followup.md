# KPL W8 未决字段复查（2026-12-10）

## `开盘啦(kpl_w8)::lead_count`

- 现存 W8 样本有变化，但变化本身不能确定统计窗口、对象范围或“领涨”的归属口径。第三方槽位提示只作候选线索；当前没有官方字段标签及范围说明，不满足定案条件。
- 开盘啦官方市场情绪介绍描述市场量能、涨停表现等产品维度，没有 W8 `lead_count` 的接口字段映射。[官方产品文章](https://www.kaipanla.com/article/39873)
- 第三方 Tushare `kpl_list` 文档描述涨停/跌停/炸板榜单，是另一接口；第三方抓包清单列出 66 项开盘啦接口，但未见 `W8`、`lead_count` 或 `ZhiShuStockList_W8` 的精确映射。它们可用于定位研究线索，不能充当 W8 字段契约。[Tushare 开盘啦榜单接口说明](https://github.com/waditu-tushare/tushare-skill/blob/master/references/%E6%95%B0%E6%8D%AE%E6%8E%A5%E5%8F%A3/%E8%82%A1%E7%A5%A8%E6%95%B0%E6%8D%AE/%E6%89%93%E6%9D%BF%E4%B8%93%E9%A2%98%E6%95%B0%E6%8D%AE/%E6%A6%9C%E5%8D%95%E6%95%B0%E6%8D%AE%EF%BC%88%E5%BC%80%E7%9B%98%E5%95%A6%EF%BC%89.md)；[第三方 KPL 抓包接口清单](https://github.com/zensu357/KPL-post/blob/main/%E5%BC%80%E7%9B%98%E5%95%A6API%E6%8E%A5%E5%8F%A3.md)。
- 重开条件：出现开盘啦对 W8 精确字段路径的官方标签/口径；或找到官方同数据日展示，可与 W8 同一股票、同一范围和同一日期逐值比对，并能区分计数窗口及累计范围。

该路径继续保持 `unverified` 并暂缓重复扫描现有两批响应。没有根据字段拼写或其他 KPL 端点的值更新主字典。
