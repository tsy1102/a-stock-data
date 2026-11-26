# Fuyao `turnover_ratio_pct` 官方契约摘录

- 核验日期：2026-11-27
- 官方公开文档：<https://fuyao.aicubes.cn/llms-full.txt>
- 获取结果：HTTP 200；该文件未提供可固定的版本号，本记录按本次在线内容登记。
- 项目本地官方契约快照：[`docs/verify/fuyao_api_full.md`](../../verify/fuyao_api_full.md)，原镜像抓取于 2026-08-22。

## 官方字段定义

在线完整契约在以下响应项中都将 `turnover_ratio_pct` 定义为换手率，数值按百分数原值表达：

- `GET /api/a-share/special-data/limit-down-pool`：`data.item[].turnover_ratio_pct`
- `GET /api/a-share/special-data/limit-break-pool`：`data.item[].turnover_ratio_pct`
- `GET /api/fund/market/snapshot`：`data.item[].turnover_ratio_pct`

本项目留存采集覆盖前两个接口；第三个接口只依据官方契约登记，不声称项目当前采集器调用或已用本项目样本复核。

## 项目路径核对

`stock_common/sc_fuyao.py` 中 `EP_LIMIT_DOWN_POOL` 与 `EP_LIMIT_BREAK_POOL` 分别指向前两个接口，`get_fuyao_limit_pool()` 返回接口 `data`，采集器保留 `item[]` 的原始键。历史 raw 路径为：

- `同花顺-fuyao::market.limit_down_pool.item.[].turnover_ratio_pct`
- `同花顺-fuyao::market.limit_break_pool.item.[].turnover_ratio_pct`

历史字段 registry 中待核的来源身份是 `同花顺-fuyao::turnover_ratio_pct`。其官方契约可核到的端点范围和项目样本覆盖范围已在裁决中分开说明。

## 留存样本范围

保留边界自 2026-10-15 起，共检查 25 个日期目录下的 Fuyao raw/meta。跌停池有 21 个非空批次、509 个数值；炸板池有 24 个非空批次、740 个数值。所有已返回 item 均含该键，所有值均可解析为数值，无空值或非数值；空列表不计为字段缺失。审计记录逐批请求日期、目录日期、采集阶段、原始文件哈希及字段覆盖，见[样本 CSV](20261127_fuyao_turnover_ratio_pct_samples.csv)和[哈希清单](20261127_fuyao_turnover_ratio_pct_manifest.json)。

样本元数据未为这两个接口提供 `source_as_of_date`。因此这里只用样本验证当前采集路径和字段值形态，不把它们当作来源日期合格的跨源碰撞证据，也不推导数据日期。
