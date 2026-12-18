# 东财新股科创成长层标志核验

目标为 `东财-event_dc(IPO发行记录)::ipo_calendar[].STAR_SIGN`。项目的 `ipo_calendar_recent()` 透传 `RPTA_APP_IPOAPPLY` 的同名键。2026-12-17 按项目东财经统一限流器串行查询该报告，保存的全量研究响应共 5,645 行，字段分布为 1：27、2：10、3：5,242、空：366。空值包括 365 条北交所记录和 1 条未上市记录。全量四列投影保存在[压缩快照](../research/20261218_eventdc_ipo_star_sign_snapshot.csv.gz)，SHA-256 为 ad3c3bf34c47986418ec9bb84a2b576b9b3d725401fd84b7a1d006495df87214。该快照保留全部记录的证券代码、简称、上市日及标志。原响应仅用于本次研究，保留的逐证券抽取见[核对表](../research/20261218_eventdc_ipo_star_sign_samples.csv)，不包含其他字段。

## 核验

[证监局指南](https://www.csrc.gov.cn/jiangsu/c105409/c7577566/content.shtml)区分存量与新注册科创成长层。[2025 年首批名单报道](https://finance.sina.com.cn/jjxw/2025-07-13/doc-inffikpm7027626.shtml)列出 32 家存量公司。其在接口中 27 家为 1，另外 5 家为 3。后者分别为寒武纪、百济神州、奥比中光、精进电动、诺诚健华，均有 2026 年调出公告，见[寒武纪](https://static.cninfo.com.cn/finalpage/2026-03-13/1225007364.PDF)、[百济神州](https://static.cninfo.com.cn/finalpage/2026-04-15/1225104478.PDF)、[奥比中光](https://static.cninfo.com.cn/finalpage/2026-04-20/1225124040.PDF)、[精进电动](https://static.cninfo.com.cn/finalpage/2026-04-25/1225195723.PDF)、[诺诚健华公告](https://epaper.cs.com.cn/zgzqb/images/2026-03/26/B070/zqB07026.pdf)。

10 家值为 2 的公司均在改革后上市。首批禾元生物、西安奕材、必贝特由[上交所](https://www.sse.com.cn/cpc/cpctheme/4th20thcpc/4th20thcpcgcxx/c/c_20251110_10797698.shtml)确认；另核对[摩尔线程](https://static.cninfo.com.cn/finalpage/2025-12-04/1224848789.PDF)、[昂瑞微](https://big5.sse.com.cn/site/cht/www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2025-12-15/688790_20251215_012C.pdf)、[沐曦股份](https://big5.sse.com.cn/site/cht/www.sse.com.cn/disclosure/listedinfo/announcement/c/new/2025-12-16/688802_20251216_1MKU.pdf)、[视涯科技](https://dataclouds.cninfo.com.cn/shgonggao/hsomarket/2026/20260323/2b8502f4cd714758b8bc96bc982c3743.PDF)、[泰诺麦博](https://static.cninfo.com.cn/finalpage/2026-07-20/1225431410.PDF)、[国仪公司](https://static.cninfo.com.cn/finalpage/2026-08-10/1225465358.PDF)、[燧原科技](https://star.sse.com.cn/disclosure/listedinfo/announcement/c/new/2026-09-10/688801_20260910_95G1.pdf)上市公告。北芯生命是新注册企业，但[调出公告](https://static.cninfo.com.cn/finalpage/2026-04-25/1225192149.PDF)后值为 3。中芯国际早在 2021 年[取消 U 标识](https://www1.hkexnews.hk/listedco/listconews/sehk/2021/0331/2021033102258_c.pdf)，值为 3。

## 结论与边界

在上述 44 条核对记录中，1 对应尚未调出的原存量成长层 27 条，2 对应新注册成长层 10 条，3 对应已调出的 7 条。原 32 家名单中的 5 家调出后为 3，北芯生命调出后也为 3。该字段反映来源对科创成长层的分类，不能直接当作当前财报盈利标志。3 在其他板块亦大量出现，故仅描述已核实的调出样本及其非上述两类标记的作用，不断言所有 3 都曾入层。空值不等于 3。未逐一核验其余 5,236 条值为 3 的记录，未推断未知编码、服务端刷新时点或历史回填规则。
