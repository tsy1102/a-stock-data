# 未知字段轮动第 29 轮：东方财富研报 `encodeUrl`

## 本轮结果

解决注册表中 `reports::encodeUrl` 的历史释义冲突，将精确路径来源内定为“研报详情页路由参数值”。该字段退出冲突状态；未创建跨源映射，也未建立来源日期锚。

## 采集检查

2026-11-28 已完成一次性采集，目标数据日为 2026-11-27。当天执行的是现有目录内 ZHB-only 刷新。此前归档的 Eastmoney 行情、资金流、Ulist239 和 Push2 源状态均为 `ok`，20 只预期证券完整、错误/缺失为 0；无需重复补采 Eastmoney。

## 证据

- 按保留边界扫描 25 个日期目录；24 个非空 `reports` 批次共 9,876 条记录，所有记录均有非空字符串 `encodeUrl`，批次内未见同一 `infoCode` 对应多个 token。一个 `status=ok` 的空批次不计覆盖。
- 三只股票、三个不同 `infoCode` 的 2026-11-27 原始记录逐一与东方财富官网详情页核对：解码 URL 查询参数与原始 `encodeUrl` 完全相同，页面标题与原始标题相同；对应 PDF URL 使用各自 `infoCode`。3/3 匹配，0 反例。
- 采集代码从 `report/list` JSON `data` 原样保留记录，故该路径映射到上游原始键的证据明确。网页核验仅说明详情页路由角色；token 的内部编码方式、有效期、生成规则和其他端点含义仍未知。

逐批 raw/meta 哈希与字段覆盖见[归档审计](20261128_reports_encodeurl_archive_audit.csv)，三条官网记录绑定见[页面观察表](20261128_reports_encodeurl_page_observations.csv)，证据及官方链接见[裁决备忘录](../adjudications/20261128_reports_encodeurl_evidence.md)，机器决定见[裁决 JSON](../adjudications/20261128_reports_encodeurl.json)。

## 队列变化

- 日常未验证路径：555 → 555（本轮目标此前为冲突，不计入未验证数）。
- 全来源未验证路径：675 → 675。
- 全来源来源内已验证路径：1,953 → 1,954。
- 字段状态冲突：5 → 4。

本轮清除历史歧义，但没有减少未知字段数；后续继续轮换未验证字段并优先选择能区分解释的官方契约和历史样本。

## 验收

裁决工具预览与应用均通过，field registry 视图已生成。`.\scripts\run_offline_checks.ps1` 全部通过：Python 语法 302 个文件，MyPy 279 个源码文件零错误，Black 285 个文件零格式问题；AxData 摘要、数据访问收口、字典同步、Canonical contract 和 registry 双重 parity 均通过。离线测试 1,715 passed、1 skipped、52 deselected（`real_network`），12 subtests passed，用时 487.13 秒。仅本地提交，不推送远端。
