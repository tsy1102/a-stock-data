# 2026-11-29 KPH 市场涨跌区间分布网页核验

核验目标：`开盘红(Levistock适配)::rise_dist`、`::fall_dist`。本记录区分 Chrome 会话观察与其他网页读取工具，不把后者伪报为 Chrome 访问。

## Chrome 会话状态

- Chrome 清单中存在浏览器 `Chrome`（browser id `3`）及标签页“开盘红-快速入门”，URL 为 `https://kaipanhong.com/quick-start/1`。标签页的标题与网址来自浏览器清单。
- 按项目网页核验流程绑定该标签页时，连续两次收到 `Timed out after 10000ms waiting for CDP command Emulation.setFocusEmulationEnabled`。刷新浏览器清单后错误仍复现。未继续对该标签页输入、导航或绕过安全层；Chrome 页面内容在本轮记为 `blocked`。

## 其他网页读取工具观察

下列页面由网页搜索/读取工具打开，**不是 Chrome 实际访问记录**。检索与页面读取发生于 2026-11-29（UTC+08:00）；该工具未暴露精确到秒的访问时间，本记录生成时刻为 2026-11-29 03:41（UTC+08:00）。

| 页面 | 可见内容 | 与本候选的关系 |
|---|---|---|
| [开盘红快速入门](https://kaipanhong.com/quick-start/1) | 官网快速入门文章索引 | 未见 `rise_dist`、`fall_dist` 或区间边界定义 |
| [开盘红 APP 介绍](https://www.kaipanhong.com/download-app) | 开盘红产品简介、下载及公司信息 | 仅作产品身份背景，无键级字段说明 |
| [开盘红盘后教程](https://www.kaipanhong.com/article/42661) | 介绍复盘、市场动向、涨停梯队及板块分析 | 说明产品复盘场景，不定义这两个接口字段 |
| [Levistock 0.1.8 PyPI 文档](https://pypi.org/project/levistock/0.1.8/) | 将 `rise_dist`/`fall_dist` 描述为各涨幅/跌幅区间股票数，展示键 `1..10` 与 `-1..-10` | 第三方适配器说明；可定位候选，不是 KPH 官方契约 |

另检索到 `kaipanhong.com/article/39873` 的页面正文描述“开盘啦〖市场情绪〗”。因 KPL（开盘啦）与 KPH（开盘红）是不同来源，本候选未将该页面作为 KPH 字段证据。

## 结果

- 官方公开网页未提供这两个 KPH 接口键的精确字段表或分箱边界；网页字段定义核验为 `inconclusive`。
- 项目没有据此推断具体百分比区间。字段的有限来源内释义依据固定版本适配器路径和三批响应内精确总量闭环，证据详见[来源内实证裁决](../20261129_kph_market_emotion_distribution.md)及[逐批审计表](../../research/20261129_kph_market_emotion_distribution_audit.csv)。
