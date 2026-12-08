# 巨潮公告 `type` 来源契约裁决

核验日期：2026-12-08。目标为精确来源路径 `巨潮(cninfo)::type`；不建立与其他来源同名 `type` 字段的映射。

## 运行路径

`stock_common/sc_datasource/_holders.py::get_strategic_announcements()` 请求巨潮资讯网官方 `POST /new/hisAnnouncement/query`。适配器将 `announcements[*].announcementTypeName` 写入返回记录的 `type`；上游值缺失或为 `null` 时写为空字符串。若公告查询无结果，代码会回退到 TDX F10 标题/日期记录，这类回退记录不含类型字段，输出的 `type` 也为空。

## 官方响应证据

使用留存的[巨潮官方响应样本](public_web/20261124_cninfo_announcement_response_sample.json)，查询时间为 2026-11-24 16:14:53（北京时间），接口为 `https://www.cninfo.com.cn/new/hisAnnouncement/query`。样本 30 条记录中，`announcementTypeName` 全部为 `null`；同条响应中的 `announcementType` 均有编码值。该差异证明两者是不同的响应字段，不能将编码串冒充类型名称，也不能从空名称字段推导编码表。

## 裁决范围

`type` 定义为**巨潮公告类型名称**，规范名 `announcement_type_name`，无计量单位。这里确认的是官方响应字段的角色及其到项目输出键的精确映射，不宣称本样本有非空类型值，不解释 `announcementType` 编码，不推断空值成因，也不把 TDX F10 回退数据算作巨潮的非空类型观测。

由于上游键名和适配器映射已经明确，30 条样本均空只限制可观察值，不再阻止登记字段语义。其他来源的 `type` 保持各自独立。

机器可读裁决见 [`20261208_cninfo_announcement_type_source_contract.json`](20261208_cninfo_announcement_type_source_contract.json)；整体轮动结果见[第 104 轮记录](../research/20261208_unknown_field_rotation_round104.md)。
