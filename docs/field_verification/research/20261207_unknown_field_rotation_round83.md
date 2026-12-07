# 未知字段轮动第 83 轮：KPL W8 `vol_ratio` 定案与东财冷却复核

复核日期：2026-12-07。目标字段为精确来源路径 `开盘啦(kpl_w8)::vol_ratio`。字段裁决使用历史 W8 与 TDX 样本。东财冷却复核中我误在盘中发出一次健康探测，详见下节；未修改生产采集脚本或冷却配置。

## 字段破解结果

- 固定版本第三方 W8 字段布局只用于将 `data.list` 数组位置 `[21]` 定位为“量比”，不作为开盘啦官方 API schema。
- 复用 W8 `Type=0` 历史响应：2026-11-20 为 23 行，2026-12-04 为 27 行；合计 50 个股票—日期样本、27 只股票。按 TDX 项目适配器、数据截止日 `2026-12-04` 读取历史日 K。W8 收盘价 50/50 与同股同日 TDX 收盘价精确相同；涨跌幅 50/50 与相邻有效日 K 计算值按 0.01 个百分点舍入后相同，样本日期逐股锚定。
- 50/50 的 W8 值均与 `当日成交量 ÷ 前 5 个有效交易日日成交量均值` 的绝对差小于 `0.000005`，最大差 `0.000004593128`；49/50 按五位小数相同，余下长盛轴承（`300718`）按六位小数相同。成交额比、以及把当日也纳入五日均量的替代公式各 0/50 命中。
- 通达信官方函数表将 `DYNAINFO(17)` 定义为“量比”，将 `DYNAINFO(16)` 定义为“前5日每分钟均量”；官方页面没有给出完整表达式。本轮据历史盘后样本实证确认 W8 的字段角色及收盘口径，不把推导表达式称为官方完整公式。
- 裁决证据文件中的“本轮没有请求东财”限定于该字段的样本核验过程；13:09 健康探测发生在字段证据完成后，作为独立运行事件记录在下节，不属于定案样本。
- 注册表已将该精确来源字段从 `unverified` 改为 `verified`，规范名仍为 `vol_ratio`，单位保持无量纲 `—`；释义明确盘中算法未确认。未添加 `mappings`，也不声称 KPL 与 TDX 同源、可替代或应调整采集优先级。

## 东财冷却问题复核

用户提出 Push2Delay 等接口过去曾可用，要求确认冷却熔断是否过严并考虑单独补采。复查 `stock_common/sc_network.py`、测试和逐源错误证据后：

- Push2 主域及其历史/编号别名共用风险组；Push2Delay 与 Push2EX 独立。配置速率分别为 Push2 `0.25 RPS`、Push2Delay `1.0 RPS`、Push2EX `0.6 RPS`；此外全东财请求仍受 `1.0 秒`全局最小间隔约束。速率和冷却是不同机制，冷却按风险组隔离、同主机不同 URL 共用对应主机状态。
- 无状态远端断连触发同主机 5 分钟保护；这不是确认封禁，也不升级；429 按 `Retry-After`/退避处理，连续 403 才暂停对应组。DNS/TLS 错误不分类为 IP 封禁。不同 URL 只在同一主机时共享该主机的冷却。
- 近期有 Ulist、账单等不同路由成功记录，Push2EX 本批也有成功响应；但 Push2Delay 与 Push2His 冷却到期后的首次真实请求仍分别无 HTTP 状态断连，且没有同一活动冷却窗口内“兄弟 URL 成功”的直接证据。不能据此证明全域熔断，也不足以安全地拆分同主机断连保护。
- 已有归档显示，今天的默认字段采集流程于 09:13:47 运行，目标数据日为 2026-12-04，采集阶段为盘前；东财部分路线失败或跳过，本轮没有重跑采集。13:09:51 我误执行 `check_em_health.py --probe push2delay`，向 Push2Delay `/api/qt/stock/get` 真实发送了一次盘中请求。它没有 HTTP 响应，状态文件记录 `remote_disconnect`，本地 5 分钟保护至 13:14:51；没有重试，也未写入采集 raw、`meta.json` 或碰撞样本。该请求违反盘中不向东财发送数据请求的约束，不能用于碰撞、字段定案或来源日期判断。目标仍是 12 月 4 日，故不再进行任何东财请求或补采。

详细代码边界与请求逐条记录见[东财冷却范围复核](20261207_eastmoney_cooldown_scope_review.md)。公开维护者 FAQ 的限流经验见[AKShare FAQ](https://github.com/akfamily/akshare/blob/main/docs/faq.md#faq-eastmoney-ratelimit)；它是第三方经验，不是东财服务端官方限流 SLA。

## 主字典计数

| 统计 | 本轮前 | 本轮后 |
|:--|--:|--:|
| 日常未验证路径 | 377 | 376 |
| KPL W8 未验证路径 | 16 | 15 |
| 状态冲突 | 4 | 4 |
| 新增跨来源映射 | 0 | 0 |

## 可复核材料

- [裁决证据](../adjudications/20261207_kpl_w8_vol_ratio_empirical_semantics.md)，SHA-256：`8a7b694bbfc677ce2fd564fe8518b77bd13a3b2f37923ba81acceaa1e68ae72d`
- [结构化决定](../adjudications/20261207_kpl_w8_vol_ratio_empirical_semantics.json)
- [逐股审计 CSV](20261207_kpl_w8_vol_ratio_tdx_audit.csv)，SHA-256：`6d8233700a2222dcbf409000aa9461265825ffbd57097d24ff978a6df690e715`
- [输入 K 线与逐行复算 JSON](20261207_kpl_w8_vol_ratio_tdx_bars.json)，SHA-256：`0ca45120dfda739cbf2276f1e2c6cec8d4542f54b29f9585417d1ecf4c2be72b`
- [2026-11-20 W8 样本](20261205_kpl_w8_20261120_sample.json) 与 [2026-12-04 W8 样本](20261205_kpl_w8_20261204_sample.json)
- 通达信官方：[公式函数表](https://help.tdx.com.cn/gspt/docs/markdown/redword/functionlist.html)、[历史 K 线文档](https://help.tdx.com.cn/quant/docs/markdown/mindoc-1ctuhthaq5qmg/mindoc-1h10g60jt68sc.html)

版本从 `17.8.60` 升至 `17.8.61`。验证结束后本地提交，不推送远端。
