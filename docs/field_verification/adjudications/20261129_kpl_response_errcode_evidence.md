# KPL `errcode` 响应状态字段裁决证据

## 精确身份与结论

本裁决仅覆盖注册身份 `市场源(market_sources)::errcode` 的三个原始响应路径：

- `kpl_sentiment.__raw_response__.errcode`
- `kpl_up_down.__raw_response__.errcode`
- `kpl_broken_ratio.__raw_response__.errcode`

将字段释义限定为 **KPL 上游 JSON 响应信封中的错误码**。当前项目适配器把字符串 `"0"` 作为成功条件；缺少 `errcode` 或值不等于 `"0"` 时走错误处理分支。该结论说明项目当前如何解释和使用此键，不声称掌握 KPL 全部非零码的官方代码表，也不将其解释为市场业务字段。

## 实现核验

`stock_common/sc_kpl.py::_include_raw_response` 在 `capture_raw=True` 时保留完整响应，并检查 `"_err" in payload or payload.get("errcode") != "0"`；发生该条件时添加 `__error__`。`get_kpl_market_sentiment`、`get_kpl_up_down` 和 `get_kpl_broken_ratio` 也都在解析前以同一条件短路。三条注册路径因此是 KPL 响应状态元数据，而不是三个行情指标。

## 留存样本审计

在 `MIN_CAPTURE_DATE=2026-10-15` 后 26 个顶层归档目录中检查各自的 `raw_market_sources.json`，没有读取边界前原始样本。对能保留完整 `__raw_response__` 的目标路径，逐项比较嵌套 `errcode` 与适配器产生的 `raw_response:errcode`：

| 检查项 | 结果 |
|---|---:|
| 有完整响应对象的路径 | 75 |
| `errcode` 为字符串 `"0"` | 74 |
| 完整响应内缺少 `errcode` | 1 |
| 目标包装对象没有 `__raw_response__` | 3 |
| 非零编码样本 | 0 |
| 嵌套值与扁平叶值不一致 | 0 |

26 个原始响应文件与 `meta.json` 的 SHA-256、逐路径值和适配器状态记录见[输入哈希清单](../research/20261129_kpl_errcode_manifest.csv)及[逐路径样本](../research/20261129_kpl_errcode_samples.csv)。目录日只用于定位采集档案，不作来源实际数据日；本裁决不依赖行情日期、市场阶段或跨源对撞。

## 证据边界

- 证据确认本项目适配器的状态判断和这三个 KPL 子接口响应键的来源内角色。
- 留存样本未出现非零 `errcode`，所以非零值的具体含义、错误分类和恢复策略未确认。
- 没有建立跨源映射，不改变 KPL 其他响应字段含义、来源身份、日期规则或采集代码。
- 第三方 KPL 逆向材料不参与本裁决。
