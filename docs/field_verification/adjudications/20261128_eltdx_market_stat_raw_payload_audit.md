# ELTDX 市场统计 `raw_payload` 来源契约核验（2026-11-28）

## 裁决摘要

- `TDX-eltdx(适配层)::global_helpers.market_stat_880005.raw_payload` 是 ELTDX `KlineSeries` 的当前响应原始 payload 字节，供协议诊断使用，不是行情业务值。
- 本项目调用 `client.bars.get("sh880005", period="day", count=1)` 时未启用 `include_raw`。固定 ELTDX v3.3.2 将 `raw_payload` 定义为响应 payload 原始 bytes；其 `include_raw` 默认关闭，故空值符合客户端契约。项目 `_jfy` 将 bytes 转成十六进制文本，归档中的 `""` 表示零长度 payload。
- 保留边界内 26 个 raw/meta 批次中，25 批通过来源成功计数资格，均在同一精确路径观察到空字符串；2026-10-19 因缺少完整接收计数排除。逐批哈希及路径/值类型见 [审计 CSV](../research/20261128_eltdx_market_stat_raw_payload_audit.csv)，规范 LF SHA-256：`30de06b5829a674a4cc02bc3a2f9c4258a7257ecd7a66e94f242ae212cf760aa`。
- 将未限定的旧身份 `::raw_payload` 退役，并登记完整路径为已验证的 ELTDX 适配层字段角色。没有启用原始报文采集，没有做跨源映射、数值碰撞或日期继承；`raw_payload` 为空不表示 `market_stat_880005` 的行情数据为空。

## 权威契约与本地调用链

固定的 [ELTDX v3.3.2 字段参考](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/docs/FIELD_REFERENCE.md) 将 `raw_payload` 说明为当前响应的原始 bytes，并在 `KlineSeries / KlineBar` 中列出 `raw_payload`。同版本 [方法参考](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/docs/METHOD_REFERENCE.md) 将 K 线接口的 `include_raw` 定义为是否保留原始 payload；固定版 [变更记录](https://github.com/electkismet/eltdx/blob/646c7a5d53cae3c243a1d6b705188fe9880a3e03/docs/CHANGELOG.md) 说明默认关闭时 `raw_payload` / `record_hex` 为空，开启后才提供原始内容。

仓库 [`requirements.txt`](../../../requirements.txt) 固定 `eltdx==3.3.2`。[`scripts/capture_tcp_collectors.py`](../../../scripts/capture_tcp_collectors.py) 的 `collect_eltdx` 将 `client.bars.get("sh880005", period="day", count=1)` 保存至 `global_helpers.market_stat_880005`，没有传入 `include_raw=True`；同函数 `_jfy` 将 bytes 序列化为十六进制字符串。因此采集值为空与接口请求选项和 SDK 契约闭合，不需要猜测字段业务意义。

## 样本范围与限制

扫描起点取 [`scripts/capture_retention.py`](../../../scripts/capture_retention.py) 的 `MIN_CAPTURE_DATE`（2026-10-15）。仅纳入目录名与 `meta.data_date` 一致、来源 `status=ok`、`n_expected=n_received=20`、`n_error=0` 的批次。未读取边界前 raw/ZHB 样本；未用运行日、采集目录名或该字段值推断来源实际数据日。此处验证字段路径、SDK 类型和原始载荷开关，不据此推断 `sh880005` K 线的来源日期。

来源契约决定文件：[`20261128_eltdx_market_stat_raw_payload_source_contract.json`](20261128_eltdx_market_stat_raw_payload_source_contract.json)。
