# 2026-11-27 东财 Push2 断连冷却策略复核

> 本文包含 2026-11-27 至 2026-12-04 早间的历史判断。2026-12-04 后续复核已缩小 HTTP 429 的跨主机作用范围：Push2 主域别名共组，Push2Delay 与 Push2EX 各自独立；当前执行规则见[12-04 冷却与补采复核](20261204_eastmoney_cooldown_followup.md)。

## 结论

不提高现有请求速率。主域别名仍按本地 0.25 请求/秒，Push2Delay 为 1.0、Push2EX 为 0.6，并受东财全局总间隔约束；公开资料未给出可据以调高的东财逐 IP 安全速率。

当前策略：无 HTTP 状态的远端断连只冷却发生问题的规范化主机组 5 分钟，不跨主域、Push2Delay、Push2EX 联动，也不由两个弱断连升级为家族冷却；HTTP 429 是明确限频信号，仍对 Push2、Push2Delay、Push2EX 触发共享冷却并尊重 `Retry-After`；连续 403 按主机组处理。5 分钟和 429 退避上限是项目运维参数，不是东财公布的承诺。

## 项目证据

- [`20261125/meta.json`](../20261125/meta.json) 记录次日补采时 Push2 样本 20 条均在请求前被抑制；这证明持久化共享状态会影响后续运行，但单凭该记录不能判定原始冷却信号是否为真实 IP 封禁。
- [`sc_network.py`](../../../stock_common/sc_network.py) 当前速率配置将 Push2 主家族限制为 0.25 RPS，`push2delay` 为 1.0 RPS、`push2ex` 为 0.6 RPS，各自按本地节奏组限流；它们另受东财总速率门槛约束。频率不变，减少的是一次含糊信号造成的跨端点停采范围。

## 公开协议依据与边界

- [RFC 6585 §4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4) 明确定义 HTTP 429 为一段时间内请求过多，响应可以提供 `Retry-After`。因此 429 是可直接采用的限流证据。
- [RFC 9110 §10.2.3](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3) 定义 `Retry-After` 的时间格式；该规范也说明 503 服务不可用响应可携带建议等待时间。
- 本轮未找到东财公开的 Push2 逐 IP 安全 RPS 或把单次 TCP 断连等同 IP 封禁的正式契约。没有 HTTP 状态码的断连可能来自服务端、连接复用或中间链路，不能单独证明限流。历史观察使其值得触发短暂停，但不支持直接将整个 Push2 家族标记为已封禁。

## 新策略的执行范围

1. HTTP 429：Push2、Push2Delay、Push2EX 使用共享家族冷却；如有 `Retry-After` 则遵从并受项目本地最大等待限制。
2. HTTP 403：连续 3 次后暂停对应端点组，不自动推断为全家族 IP 封禁。
3. 无 HTTP 响应的远端断连：只暂停规范化主机组 5 分钟；同主机重复断连重新暂停 5 分钟，不按弱信号延长。未被冷却的其他主机可按已配置的备用顺序尝试。
4. 不因多个无状态断连自动升级为家族冷却。只有明确 HTTP 429 使用跨 Push2 家族的 `Retry-After`/退避规则；该规则依据公共维护资料报告的共享出口限流经验，不代表东财官方配额承诺。
5. DNS、TLS、普通超时和其他未达到断连确认条件的传输错误：保持其现有有限重试和独立诊断，不累加 Push2 封禁状态。
6. 更新前遗留的家族级 `remote_disconnect` 状态缺少端点级证据；读取时将其收敛为最多 5 分钟的兼容暂停。显式 HTTP 429 状态不做此迁移。

原策略调整回归时没有执行真实东财探测；后续 2026-11-27 09:09 的生产采集证据见下节。本轮新增诊断分类只使用留存文件和离线回归，没有额外向东财探测。

## 2026-11-27 盘前采集复核与官方资料补充

### 最新采集证据

- [`20261126/raw_push2.json`](../20261126/raw_push2.json) 的 `stocks.600519.__error__` 记录 `push2delay` 与 `push2` 两个端点都实际发出请求（各 `attempts=1`），并都以 `RemoteDisconnected` 结束；没有 HTTP 响应码。之后 `push2` 其余 19 条证券记录在请求前被本地冷却抑制。
- 同目录 [`meta.json`](../20261126/meta.json) 中 `em_kline_f61`、`em_fund_flow`、`ulist239`、`clist` 与 `slist` 的相关请求也被标为请求前抑制；它们不是另外发生的远端失败。该批诊断没有观察到 HTTP 403 或 429。
- 近几次保留记录显示：2026-11-24 有少量实际传输失败；2026-11-25 的相关 Push2 请求在请求前被抑制；11 月 27 日再次实际请求后又遇到断连。可确认的失败链条是“无 HTTP 响应的连接断开 → 本地家族冷却 → 后续源跳过”。不能据此确认是东财 IP 封禁，也不能把后续大量跳过算成大量独立失败。

### 官方资料与判定边界

- [东方财富网法律声明](https://about.eastmoney.com/home/legal)要求不得造成不合理或不成比例的高负载，并保留限制、暂停或终止访问的权利；该声明没有公布 Push2 的逐端点或逐 IP 安全 RPS，因此不能用它推出新的数值限额。
- [RFC 6585 §4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4)将 HTTP 429 定义为一段时间内请求过多，`Retry-After` 可以给出等待时间；其 §7.2 同时指出服务端不必为限流返回 429，也可以直接丢弃连接。因此“没有 429”不能排除限流，“RemoteDisconnected”也不能单独证明限流或 IP 封禁。
- [RFC 9110 §15.5.4](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.4)说明 403 表示服务器理解请求但拒绝履行，拒绝原因不必然是 IP。它比无响应更能证明服务器拒绝了请求，但仍不能单凭状态码断定 IP 封禁。
- 项目请求设置 `proxies={"http": None, "https": None}`，只说明 requests 层不使用显式代理；它不能越过 Windows TUN/VPN、路由和 DNS 配置。因此本次报错无法区分东财侧断连与本机/中间网络路径问题。项目不应为此自动切换 IP 或绕过已确认的共享冷却。

### 结论与后续策略

1. 保持现有 Push2 0.25 RPS 及分组冷却阈值；本次首个失败就出现在低频实际请求上，公开资料也没有可据以提速的官方阈值，放宽限流不能解决已观察到的连接断开。
2. 不把当前故障报告为“已确认 IP 封禁”。应分别记录 `peer_disconnect`、`rate_limited_response`、`dns_resolution_failure` 与 `suppressed_before_request`；后者只统计本地保护器跳过数。
3. 诊断器此前把所有 `suppressed_before_request` 固定标为 `circuit_breaker`，且只从 URL 提取主机名，导致 Push2 冷却记录的风险类型错误、主机为空。现修为按错误标记区分 `provider_cooldown` 与 `circuit_breaker`，从 `domain=` 解析主机，并将含 `RemoteDisconnected` 的已尝试请求单列为 `peer_disconnect`。历史 `meta.json` 不回写，未来批次开始使用新分类。
4. 本轮只用留存 raw/meta、实现和公开规范核对；诊断代码的离线回归不向东财发送请求。

## 2026-12-03 冷却时长复核

### 本轮证据

- 17:44:21（北京时间）`push2.eastmoney.com` 出现一次 `RemoteDisconnected`。该请求由 `--dry-run` 的旧实现意外发出；现已将 dry-run 改为零网络访问并加入回归。它是实际传输断连，但不应被误称为用户要求的采集失败。
- 17:50:44 `push2delay.eastmoney.com` 在真实采集中再次出现 `RemoteDisconnected`。没有 HTTP 状态码、DNS 错误或 TLS 错误；其余股票请求被本地保护器跳过，不能统计成独立的远端失败。
- 两个不同端点组在 10 分钟内断连，满足原有共享冷却触发条件。由于 12 月 2 日已有一次家族级断连记录，旧的统一 3 倍、24 小时递增策略将本次家族暂停放大到 6 小时 45 分钟。第一条信号来自错误的 dry-run 探测，且两条信号都没有 HTTP 限流状态码；这个时长对弱传输证据过于保守。

### 调整后的策略

1. 保留 Push2、Push2Delay、Push2Ex 各自的本地节奏和单端点 5 分钟断连冷却；同端点重复断连不递增。
2. 两个不同 Push2 节奏组在 10 分钟内断连时仍短暂暂停家族，避免当轮继续切子域探测；首次 5 分钟，后续同类确认按 2 倍递增，最高 30 分钟。
3. 只有相同证据类别才继承递增等级。无状态断连不继承 HTTP 429 的级别；HTTP 429 继续使用原有 3 倍退避、20 小时本地上限，并遵守 `Retry-After`。
4. 读取旧状态时，将 `repeated_remote_disconnect` 的截止时间压到最后一次确认后的 30 分钟；单次旧 `remote_disconnect` 仍只保留 5 分钟兼容暂停。过期状态不再阻止请求。
5. 参考采样修复后，东财请求仍由 `_quick_request` 先检查持久冷却；冷却有效时不会触发 DNS 或发送 HTTP。不得通过删除状态、换子域或关闭限流来提前采集。

### 公开证据边界

- 东方财富[法律声明](https://about.eastmoney.com/home/legal)禁止造成不合理或不成比例的高负载，并保留限制访问的权利，但未公布 Push2 的逐 IP 或逐端点速率。
- [RFC 6585 §4 和 §7.2](https://httpwg.org/specs/rfc6585.html)定义 429 为限流响应，同时允许服务端在限制资源使用时直接丢弃连接。因此 `RemoteDisconnected` 是有用的传输证据，但不足以证明 IP 封禁，也不足以支撑与明确 429 相同的数小时递增。

## 2026-12-03 参考采样器熔断范围复核

- 本次 AxData/efinance 全接口样本中，`eastmoney_stock_sector_belong` 经 `push2delay.eastmoney.com` 一次远端断连后，旧参考采样器将 `source_code=eastmoney` 全局标停，连不同路径和 efinance 路线也被合成阻断。该行为是采样器自己的来源级短路，不是网络层 Push2 冷却规则要求的范围。
- 当前 `sc_network` 将 Push2、Push2Delay、Push2EX 分成不同端点节奏组；单次无响应断连只冷却对应端点。跨不同 Push2 节奏组的重复断连才按现有证据策略短暂共享家族冷却；明确 429 和连续 403 另按风险组处理。故采样器改为对 Eastmoney 逐接口停止，其他 Eastmoney 路线继续经过网络层的真实端点/风险组冷却检查。
- 该改动不清除、不绕过持久冷却，也不提高请求速率。对同一接口触发 403/429 或连续三次失败仍停止该接口；此后独立接口是否可请求由 `sc_network` 判断。续采只选择 Eastmoney 与修复 HEAD 语义的 CNInfo，沿用 20 股样本池和原数据日；不重试已出现独立传输失败的交易所、Sina、TDX 或 KPH 路线。
- 19:14:18 的定向续采中，`push2delay.eastmoney.com` 的板块归属请求发生一次 `RemoteDisconnected`；19:16:54，`push2his.eastmoney.com` 的历史行情请求也发生一次 `RemoteDisconnected`。两次都是不同 Push2 节奏组、没有 HTTP 状态码，间隔不足 3 分钟，按现行规则触发家族暂停；状态记录的截止点为 19:46:58（30 分钟上限，因此前同类事件级别已递增）。这支持短时家族保护，但不能确认 IP 封禁。
- 在 Push2 家族暂停前，东财其余 90 条成功响应中包括 20 股行情/快照、DataCenter 财务和持股人数、龙虎榜及其他路线；DataCenter 之后仍未进入 Push2 家族冷却。当前采集汇总中 efinance 为 9 条 `sampled`、8 条本地 `provider_cooldown`、1 条 `failed`；其中 8 条冷却状态不是新收到的 HTTP 429。另有 `emh5.eastmoney.com` 股东详情 3 次读取超时，已停止该独立路线。由此确认：之前整个 `eastmoney` 与 efinance 路线被一处 Push2Delay 失败一并挡住，属于参考采样器的范围错误；现在逐接口停止后，独立东财路线可继续。家族冷却仍只适用于 Push2 端点族在不同节奏组的重复断连。
- 本次定向续采已实际验证修正后的范围；Push2 家族冷却仍在有效期时不再补采或探测其子域。下一轮正常采集由 `sc_network` 按各自本地/家族冷却状态处理；原始失败与冷却跳过均保存在参考归档中。后续采集摘要还会显式写入 `source_stop_reasons` 和 `interface_stop_reasons`，以便区分源级与接口级停止。

## 2026-12-03 续采后的弱断连时长复核（覆盖本日较早策略）

- 上节记录了当时的 30 分钟上限；续采实测中，Push2Delay 与 Push2His 两个不同节奏组在约 3 分钟内分别断连，因旧家族历史等级触发 30 分钟暂停。没有收到 HTTP 状态码，旧等级还可能包含错误 dry-run 探测，因此这段时长对弱信号过长。
- 保留“两组独立断连后短暂停家族”的保护，端点本地断连仍暂停 5 分钟；把共享家族弱断连改为固定 5 分钟、不递增、不继承旧等级。读取旧 `repeated_remote_disconnect` 状态时，以最后一次事件后 5 分钟为上限并重置等级；过期状态按正常流程清理，不手动删除。
- 该修订不改变 Push2、Push2Delay、Push2EX 的各自请求频率，不改变连续 403 和 HTTP 429 规则。HTTP 429 仍是明确限频响应，保留 `Retry-After` 与独立退避等级；当前补采没有收到 429，因此没有证据放宽其规则。
- 本次不在共享弱断连窗口后追加探测。独立 DataCenter/eFinance 路线已成功采样；后续 Push2 请求等待既有端点状态自然到期，并由正常采集复验。
- 公开交叉核对：AKShare 维护的[东财 RemoteDisconnected/限流 FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)说明，Push2 实时行情、历史 K 线、板块和资金流接口会按客户端 IP 共同受限，首次通常约 5 分钟恢复；恢复后立即大量请求可能更快再次触发、且超过 15 分钟。该项目经验不是东方财富官方限流合同，但与本次 Push2Delay/Push2His 两个节奏组断连、DataCenter 仍成功的样本一致。结论是保留 Push2 家族 5 分钟短暂停、各接口本地节奏独立；不把 DataCenter 等非 Push2 路线纳入家族熔断，也不在同一续采中用其他 Push2 子域绕过冷却。

## 2026-12-03 20:37 单路线补采复核

- 按修正后的 A 股 `fs` 串和 `fid=f12` 对 `get_realtime_quotes_by_fs` 单独续采。第 1–4 页均返回成功，目标池只命中 `920508`、`920118` 两只；第 5 页以 `RemoteDisconnected` 结束，无 HTTP 状态码。总数为 5,933，分页按代码排序；本次记录为 `partial`、2/20 命中，不具备全池覆盖资格，也不用于正式碰撞。
- 冷却状态显示本次 `push2.eastmoney.com` 端点组仅暂停 20:37:49–20:42:49。更早的 `push2delay` 端点暂停和 Push2 家族暂停均在本次请求前已过期；本次单端点断连没有再次生成有效的家族级暂停。20:43:46 检查时这些冷却均已过期。
- 该失败发生在单端点请求，不证明全东财 IP 封禁，也不证明 5 分钟冷却过长。结合 AKShare 对大批量分页恢复后立即重跑可能再次触发限流的经验，以及每日单源补采上限，本日已完成一次 efinance 定向补采，不再重试 Push2 分页或换 Push2 子域探测。后续由正常采集在冷却自然结束后复验。

## 2026-12-04 定向补采与冷却复核

- 2026-12-04 01:29 的完整采集把 `push2.eastmoney.com` 与 `push2delay.eastmoney.com` 的无 HTTP 响应断连记录为端点/家族冷却；当时 `em_kline_f61`、`em_fund_flow`、`clist`、`slist` 的部分请求因本地冷却在发出请求前被抑制。冷却状态文件显示家族暂停至 01:34:28。02:17:41 Push2Delay 再次发生单端点断连，其暂停至 02:22:41；这两个时间均早于本轮补采。
- 04:14:40 的 `ulist239` 定向补采从 `push2delay.eastmoney.com/api/qt/ulist.np/get` 成功取得 20/20 股，0 错误、0 缺股；原始 `f297` 全部为目标数据日 2026-12-03。它证明同一 Push2Delay 域在冷却到期后可恢复，并未持续全局封禁。
- 为验证同域另一接口，只在原数据日目录定向补采 `em_fund_flow`（`/api/qt/stock/get`），20 股串行样本中 13 股成功；920118 遇到一次无 HTTP 状态的 `RemoteDisconnected`，之后 6 股按该端点冷却策略跳过。状态记录为 5 分钟 Push2Delay 端点暂停，至 05:48:08；未观察到 DNS 失败、HTTP 403 或 429。采集后的 `em_fund_flow` 没有可信 `as_of_date`，这些记录仅作采集与传输诊断，不进入正式碰撞。
- 两条独立 Push2Delay 路线一条 20/20 成功、另一条在一次断连后部分成功并安全停止，说明冷却不是“东财所有接口一律封禁”。当前策略保留：Push2、Push2Delay、Push2EX 各自独立节奏组；单次无响应只暂停故障端点 5 分钟；只有不同端点组在 10 分钟内分别断连才启动固定 5 分钟家族暂停；HTTP 429 仍尊重 `Retry-After`，连续 403 仍按端点计数。没有证据支持缩短单端点冷却或在断连后立即重试，因此本轮不改冷却参数，也不立即重采。
- 本轮完整离线验收中，东财风险控制用例通过，包括固定家族短暂停、单端点 403 连续计数、429 的 `Retry-After` 和 DNS 失败与冷却状态隔离。公开资料交叉核查：东方财富[法律声明](https://about.eastmoney.com/home/legal)禁止造成不合理或不成比例的高负载，但没有给出 Push2 的精确安全速率；AKShare 的[RemoteDisconnected/限流说明](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)记录 Push2 行情、K 线、板块和资金流可能按客户端 IP 共同受限，首次恢复常约 5 分钟，恢复后立刻重发大量请求可能延长限制。这与本轮 5 分钟端点保护及恢复后的小批量成功/断连并存的实测相符，但不等同于官方限流承诺。
- 初次参考接口摘要把 8 条 Push2/Push2His efinance 路线标为 `rate_limited`，但其原始事件均为请求前 `provider_cooldown`、HTTP 状态为空；它们在 01:30:48 紧随 01:29 的断连发生，没有实际到达上游。此摘要标签不能解读为东财返回了 403/429。
- 02:17 的续采元数据记录了 `base_info`、`quote_history` 等 `daily_sample` 名称，但原筛选器只接受 `get_base_info`、`get_quote_history_single` 等函数名，导致本应续采的路线仍沿用旧状态。筛选器现兼容函数名、`daily_sample` 名称及 clist 分页事件名；离线回归覆盖了本地冷却后续采。
- 06:27:36 按原 20 股池单独续采 `get_base_info`，确认路由已真正发出一个 Push2 请求；上游以 `RemoteDisconnected` 关闭连接，没有 HTTP 状态码。后续股票按该端点的本地冷却停止，路线结果 0/20。本次不继续重试其他 Push2/Push2His 路线；没有观察到 DNS、403 或 429。此结果说明当前主要问题是接口在实际请求时断连，而不是 5 分钟冷却时间挡住一条已可用的接口。
- 参考路线摘要已修正为把本地 `provider_cooldown` 与上游 403/429 分开统计。综合 04:14 Ulist 20/20 成功、05:42 资金流 13/20 后断连、06:27 Push2 `stock/get` 首次实际请求即断连，保留端点分组与 5 分钟弱信号冷却；不缩短冷却、不跨风险组绕过，也不据无 HTTP 状态断连认定 IP 已封。

## 2026-12-04 冷却范围复核

- 最新状态文件里的 01:29、02:17、05:43、06:27 断连冷却在 07:07 前均已到期；这些记录没有 HTTP 403/429。12-03 采集中的 Push2Delay `ulist239` 为 20/20 成功；同主机 `/api/qt/stock/get` 资金流在 13 只成功后遇到一次 `RemoteDisconnected`，说明同一主机不同路由当天表现有差异，但不能单凭此证明其限流配额彼此隔离。
- 对此前规则的纠正：两种不同 Push2 节奏组的单次断连曾合并成家族级 5 分钟熔断，导致没有响应码的弱信号跨主机抑制请求；取消该升级。无状态断连现在只暂停规范化主机组 5 分钟，Push2 主域别名仍归一为同一主机组；Push2Delay 与 Push2EX 不受这类本地断连连带暂停。其余全局 1 秒总间隔和分主机 RPS 不变。
- 明确 HTTP 429 与无状态断连区别处理。AKShare 维护 FAQ 报告 Push2 行情、K线、板块和资金流可能按客户端 IP 联动限流，通常首次约 5 分钟恢复，并提醒等待期间不要重复调用；因此明确 429 仍对 Push2、Push2Delay、Push2EX 使用共享冷却及 `Retry-After`。该来源是维护者经验，不是东财官方额度合同。AKShare Issue #7230 另记录了某 macOS 环境主 Push2 断连而 Push2Delay 可用，支持不要把单次无状态断连推广成家族封禁，但不足以推翻 429 家族冷却。
- 单一主机内仍按域名而非 URL 路径共享弱断连冷却；现有日志不足以证明 `/ulist`、`stock/get` 等路径可安全拆分熔断。定向补采不重复已补过的 `ulist239`、`em_fund_flow`，也不重复已实际尝试的 efinance `get_base_info`；只在明确到期且符合每来源每日一次规则时，才考虑未补采的来源。

## 2026-12-04 07:55 冷却到期后的定向补采复验

- 在旧冷却均自然到期后，按 `--date 20261203 --only 'push2,em_kline_f61,clist,slist'` 做一次定向复验。Push2 路由先向 `push2delay.eastmoney.com` 实发 1 次请求并遇到无 HTTP 状态的 `RemoteDisconnected`，随后备用主域 `push2.eastmoney.com` 也实发 1 次并同样断连；两者之间没有家族弱断连冷却阻断，且没有 HTTP 403/429。这验证了主域和 Delay 的弱断连隔离与备用路由确实生效。
- 两个主机组各自断连后，`em_kline_f61`、`clist`、`slist` 在请求前分别被其实际路由涉及的 Delay/主域主机冷却挡住，均未产生新的上游请求；没有新增成功样本。该结果说明改动解决了“不同主机弱断连相互连带”的调度问题，但当前这一时段两条主机路径都断开，不能据此把剩余字段缺口归咎于过短冷却，也不能确认是东财 IP 封禁。
- 按补采规约不在同一数据日对相同来源继续反复请求。冷却状态保留至自然到期；本次补采增加的失败 raw/meta 已保存到本地诊断备份，正式 `raw_*.json` 与 `meta.json` 已恢复到补采前证据，覆盖索引已按恢复后的归档重算。没有清除冷却，也没有继续切换 Push2 子域探测。

## 2026-12-05 当前冷却边界复核与续采

- 当前实现与每日运行卡按规范化主机组冷却：`push2`、`push2his` 和编号别名共用主组；`push2delay`、`push2ex` 各自独立。无状态断连暂停发生问题的主机组 5 分钟且不递增；新 HTTP 429 状态也按规范化主机组记录并遵循 `Retry-After`。只有兼容读取仍有效的旧版 `eastmoney_push2` 共享状态可能短暂跨组生效，新状态不再写入该共享范围。当前行为以 [`sc_network.py`](../../../stock_common/sc_network.py) 和 [`DAILY_RUNBOOK.md`](../DAILY_RUNBOOK.md) 为准；本文前文所述“429 跨 Push2 家族共享冷却”是旧策略记录，已被当前实现取代。
- 12-04 数据日的完整采样显示 8 条 efinance 路线因请求前 `provider_cooldown` 得到 0 个成功样本。冷却自然到期后于 12-05 05:42 做了一次仅针对这 8 条路线的续采，20 股池不变，没有重新访问其余 257 条 AxData 接口。8 条路线实际使用 `push2.eastmoney.com` 或 `push2his.eastmoney.com`，不是 Push2Delay。首条 `/api/qt/stock/kline/get` 对 600519 实际发出请求后收到无 HTTP 状态的 `RemoteDisconnected`；同一主组后续股票及其余 7 条路线均在请求前被本地主机组冷却跳过。没有 HTTP 403/429，也没有新增成功样本。摘要和逐请求记录见 [`20261204/reference_repository_capture_summary.json`](../20261204/reference_repository_capture_summary.json) 与 [`reference_repository_capture.jsonl.gz`](../20261204/reference_repository_capture.jsonl.gz)。
- 本次续采没有测试 Push2Delay。该数据日 `ulist239` 已有 20/20 成功样本；资金流、板块列表和 `/stock/get` 已有实际尝试及断连记录。结合同日既有请求，不再对 Push2 或 Push2Delay 做第二次人工补采。当前没有证据证明 IP 已封，也没有证据支持缩短 5 分钟弱信号冷却或按 URL 路径拆分主机组；后续由新的正常采集任务复验。

## 2026-12-05 06:19 Push2Delay 单源补采复核

- 更正上一节：12-04 数据日的 `em_fund_flow` 在 12-05 04:42 的缺源续采中是请求前 `provider_cooldown`（`attempts=0`），并没有实际访问上游；上一节将其概括为已有实际资金流请求不准确。该次 `raw_em_fund_flow.json` 的 20 只股票均缺值。
- Push2Delay 冷却自然到期后，按运行卡备份 `raw_em_fund_flow.json` 与 `meta.json`，对同一数据日执行一次 `--only em_fund_flow`。首只 600519 实际发出 1 次请求，收到无 HTTP 状态的 `RemoteDisconnected`；来源按既有策略停下余下 19 只，成功 0、跳过 19。没有 HTTP 403/429，也没有证明 IP 被封。持久化补采摘要见[单源补采证据](../20261204/eastmoney_cooldown_20261204/20261205_push2delay_em_fund_flow_retry.json)。
- 因本次补采没有新增成功样本，正式 raw/meta 已恢复到补采前哈希（raw `6CE5B58B…2059A5E`、meta `422A3B7D…BB506D`）。该实测说明冷却到期后并未继续拦截请求；缺口仍是上游/中间链路断连。保留 Push2Delay 独立的 5 分钟无状态断连冷却及同一来源单次失败后停止策略，不缩短冷却、不按 URL 路径拆分，也不再对 12-04 的该接口重复补采；等待后续正常采集复验。
