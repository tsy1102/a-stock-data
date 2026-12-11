# 东财 `stock/get::f2` 十档盘口候选与采集范围审计（第 152 轮）

日期：2026-12-11。精确身份：`东财-push2(stock/get)::f2`。本轮只核实该路径为何未出现在现有响应，以及可公开检索到的接口线索；不把 `clist` 或 `ulist239` 的同码释义转移到 `stock/get`。

## 结论

保留该路径为 `unverified`，不写入语义、单位或来源映射，也不把它判为误登记路径。项目保留样本中 `f2` 确实没有出现在 `stock/get` 的 `data` 对象，但项目请求使用 `fltt=2`；公开的第三方前端逆向资料指出，十档盘口扩展字段需使用 `fltt=1` 和专用字段集合，并将 `f1/f2` 列作买十的价格/数量对。该资料不是东财官方 schema，且无法证明项目当前参数应返回该字段。因此，现有 `f2` 缺席不能作为退役路径的证据，也不足以把候选释义定案。

本轮将精确身份登记为 `deferred`，避免重复依据同一批 `fltt=2` 响应猜测。下一次只在取得官方对精确键的说明，或通过已限流、可审计的 `fltt=1` 样本确认实际返回字段、档位和值单位后重开。未执行东财 API 请求；没有修改采集器、请求参数、限流、registry 或字段状态。日常未知路径仍为 **317**。

## 项目实际请求与透传路径

- [`capture_catalog.py`](../../../scripts/capture_catalog.py) 将 `EM_FULL_FIELDS` 定义为 `f1`–`f250`。
- [`collect_push2`](../../../scripts/capture_http_collectors.py) 请求 `https://push2delay.eastmoney.com/api/qt/stock/get`，参数为 `fltt=2`、`invt=2` 和上述全字段列表；只有 DNS 预检明确失败且未发出请求时才向主域回退。
- 成功响应的 `payload.data` 被原样放入 `raw_push2.json` 的 `stocks.<code>.data`，未由项目过滤或重编号。故归档中未出现 `data.f2` 是当前请求模式的真实响应结构，不是项目解析器删掉该键。
- 注册表中 `东财-push2(stock/get)::f2` 没有自己的已验证含义或来源契约；兼容聚合记录把同一短码的旧信息关联到 `东财-clist` 与 `东财-ulist239(np/get)`。这两条接口各自的 `f2` 仍按其完整身份保留，不能据短码相同推断 `stock/get::f2` 是“现价”。

## 保留样本及日期资格

按 `MIN_CAPTURE_DATE=2026-10-15` 扫描全部含 `raw_push2.json` 与 `meta.json` 的日期目录：共 30 个归档；其中 11 批 `push2` 完整成功、`n_error=0`、20/20 股票有响应，且 `meta.data_date` 与目录一致。只有这 11 批计入正式结构样本，其余 19 批（失败或部分失败）只列在审计清单中，不用于判断字段缺席。

Push2 元数据的 `as_of_date` 为空，因此逐条使用已验证的同记录 `东财-push2(stock/get)::f86` 时间戳作日期见证：合格批次 220/220 行的北京时间日期都等于归档 `data_date`，时间范围为 15:31:xx–16:12:xx；11 批根级 `market_phase` 均为 `closed`。2026-11-06 归档是在 2026-11-08 重新取得，但每条 `f86` 仍指向 2026-11-06 收盘后的响应日期；没有把采集自然日误作数据日。

逐批状态、目标日、来源采集时间、`f86` 日期范围和 raw/meta SHA-256 见[逐批审计清单](20261211_push2_f2_manifest_round152.csv)。220 条合格股票记录的证券代码、`f2` 键存在性、`f43`/`f86` 对照、响应键数及归档 SHA-256 见[逐行样本表](20261211_push2_f2_samples_round152.csv)。

| 审计项 | 结果 |
|:--|--:|
| 保留期内含 Push2 raw/meta 的目录 | 30 |
| 完整、零错误且来源日期合格的批次 | 11 |
| 正式样本股票-日期记录 | 220 |
| `stocks.<code>.data.f2` 存在 | 0/220 |
| `stocks.<code>.data.f43` 存在 | 220/220 |
| 已验证日期锚 `stocks.<code>.data.f86` 存在且北京日期匹配 | 220/220 |
| 每条成功响应的原始 data 键数 | 114（220/220 一致） |
| 合格批次的主机 | `push2delay`（20/20 每批） |

## 公开资料线索与边界

1. [Eastmoney 官方“超级 Level-2”产品说明](https://zqhd.eastmoney.com/Html/aghd/native/6/20180415/html/share1.html?ad_id=waptg_hskh_sy_hqxfbanner_01_01_01_0)描述买六至买十等十档行情功能；页面没有给出 `stock/get` 的 `f2` wire-key 映射。
2. [PA_Agent 对 Eastmoney 官方 `vendor.js` 的逆向实现](https://github.com/theneao/PA_Agent/blob/main/pa_agent/data/eastmoney_quote_api.py#L397-L460)称十档扩展需要 `fltt=1` 与专用字段集合，将买六至买十表示为 `f9/f10`、`f7/f8`、`f5/f6`、`f3/f4`、`f1/f2`，并称无超级 Level-2 权限时相关键返回 `-`。这是个人维护的逆向实现，不是东财发布的字段契约；它只提供了强线索，不能单独证明当前项目账户权限、当前端点行为、单位或数据日期。
3. [第三方 Eastmoney API 路由参考](https://github.com/wonchermaine960/eastmoney-cli/blob/main/docs/API.md#L213-L218)把 `ulist/clist` 的 `f2`（现价）与 `stock/get` 的 `f43`（现价）分开。这与本项目完整身份规则相符，但不用于判定本路径含义。

## 处理与重开条件

- `field_registry.json` 中 `东财-push2(stock/get)::f2` 继续保持空语义的 `unverified`；不更新主字典，不创建映射，不影响 `东财-clist::f2`、`东财-ulist239(np/get)::f2` 或其他同编号路径。
- `collision_target_reviews.json` 暂缓该精确身份，避免重复检查已知不适用的 `fltt=2` 样本。
- 满足以下任一项后重开：
  1. 东方财富官方前端/接口说明精确映射 `api/qt/stock/get` 的 `f2` 并说明它与档位、价格/数量关系及单位；
  2. 在项目现有限流与可审计采集机制下取得 `fltt=1` 专用字段集合的来源响应，留存完整请求参数、权限/返回状态、`f1/f2` 原始值和同记录 `f86` 日期见证；若仅返回占位符或字段缺失，不作语义定案。

本轮没有运行采集，也没有增加东财请求数。采用两种请求模式合并或对 20 只股票追加第二轮请求会改变数据格式/请求负荷；在官方契约或权限可用性确认前不改采集器。
