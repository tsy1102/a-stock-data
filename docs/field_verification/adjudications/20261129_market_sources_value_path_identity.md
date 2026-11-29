# `market_sources.value` 完整路径身份裁决（2026-11-29）

## 裁决

将旧身份 `市场源(market_sources)::value` 标记为 `disproved / retired_legacy_path`。这个决定只否定未限定路径的旧身份，不否定采集值，也不解释字段业务语义。

在保留边界 2026-10-15 之后的 26 个 `raw_market_sources.json` 中，`value` 只出现于以下两条精确路径：

- `plate_rotation_matrix.plates[].cells[].value`
- `plate_rotation_top[].value`

因此将两条实际路径分别登记为 `unverified / runtime_path_unregistered`，规范名、含义和单位保持空白，并列入未知字段队列。两条路径均属于同一个复合采集容器；本裁决不证明它们来自同一响应、同一提供方或同一数据时间。

## 原始路径与历史血缘

- 26 个留存 raw/meta 目录的完整路径、值数量、目录/请求/矩阵日期、逐单元状态和 raw/meta 字节哈希见[路径审计表](../research/20261129_r48_market_sources_value_path_audit.csv)。其中 23 个目录含有效矩阵值，共 4,600 个矩阵 `value` 与 230 个 top `value`；其余空响应不当作字段值证据。raw 样本均不早于 `scripts/capture_retention.py` 的边界。
- 当前 `scripts/capture_catalog.py` 将 `plate_rotation_matrix` 和 `plate_rotation_top` 登记为同一采集单元的两个输出路径。当前 `scripts/capture_field_probe.py` 从矩阵前 10 行的首个 cell 组装 top 列表。
- `git` 历史显示 2026-11-08 前，采集器为 top 另调用一次同接口 `get_plate_rotation_top(source="kaipan", days=20, n=10)`；该函数又请求 `/api/getPlateRotatData`，参数 `from=kaipan`。因此不能把历史全部 `plate_rotation_top[].value` 定义为从矩阵对象直接复制的派生值。留存样本中的 top 值与对应矩阵切片逐批相同，只证明值相等，不能抹去请求血缘差异。
- `stock_common/sc_plate_rot.py` 将接口数字单元解析为 `value`，本地说明把 `from=kaipan` 描述为强度分；`capture_catalog.py` 仍将该单元标为 `provider_hint=开盘啦`、`identity_status=unconfirmed`。这些代码注释不是上游契约。

## KPL 强度交叉核验边界

对 R47 的 8 个完整成功 KPL/矩阵批次重新按矩阵首个单元日期筛选，只保留矩阵最新日期等于目标交易日的 6 批、60 个同板块代码比较：

- 54/60 精确相等；另有 3/60 在 2026-11-27 的差异为 0.84%–1.29%；
- 2026-11-18 还有 3/10 差异为 2.80%、6.83% 和 9.43%，不是可统一解释为舍入的微差；
- 2026-11-16、11-24、11-25、11-26 四批各 10/10 精确相等；2026-11-17 和 11-19 的矩阵首日期早于目标日期，不作为严格同日比较。

直接 KPL 采集走 `get_kpl_plate_strength()`，但采集器未传入可选历史 `date`，原始响应也不提供 `source_as_of_date`。KPL 与矩阵单元的采集开始时间约相隔 2 秒，不能用目录日期或请求目标日代替 KPL 响应日期，也不能把 54 个精确命中与 3 个小差异折算成“全部吻合”。

开盘啦官网说明其板块强度是多维综合指标，见[官方说明一](https://www.kaipanla.com/article/38493)和[官方说明二](https://www.kaipanla.com/article/39810)。两篇资料没有公布本项目使用的 `duanxianxia.com/api/getPlateRotatData` 字段表，也没有把其返回路径逐项映射为官方字段。故“开盘啦板块强度”仍是待核假设，不作为这两条路径的定案释义或跨源映射。

## 结论边界

本次仅做完整路径身份修复，不改采集源、接口、缓存、限流或日期策略，不新增 `mappings`，不把数据目录日期赋给任一路径。下一轮如要定案，须继续补足该响应到开盘啦官方字段/页面指标的精确映射，并解决 11-18 的三条显著差异及 KPL 观测日期缺口。原始归档不改写。
