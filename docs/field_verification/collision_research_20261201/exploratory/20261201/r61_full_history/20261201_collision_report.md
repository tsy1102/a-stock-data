# 全源对撞报告（20261201）

> 交易数据窗口配置：全部历史日期（`--all`），行情数据截至 20261201
> 行情窗口：20261015 ~ 20261130（30 个不同交易日）｜字段 1400 个｜样本值 1961936 条
> 新闻/公告自然日窗口：20261015 ~ 20261201
> 主攻目标（unverified）=2｜可审定新候选=0｜首次发现新候选对=0｜已登记关系复验=0｜异号同义 0 / 同号镜像 0

> **规则**：L1 每日需≥18 组有效配对，并至少有5 组信息配对；双方同时为 0 或同时缺失不计命中率，一侧为 0、另一侧非 0 按失配计。信息配对命中率≥90%，且覆盖至少 3 个独立交易日/自然事件日；同一来源族不作为跨源证据；盘中快照不计入 L1。JSON `daily_sample_counts` 与 `daily_informative_sample_counts`分别保留每日有效配对数和 L1 信息配对数。（详见 `COLLISION_RULES.md`）。本引擎只发现、不写字典；新定案经 field_dict.md 订正后由 sanctioned 管线 ingest。

---

## 一、L1 / L1-U 新候选 — 异号同义（跨编号，高价值）(0)

_本轮无异号同义候选。_


## 二、L1 / L1-U 新候选 — 同号镜像（同编号，低优先级）(0)

_本轮无同号镜像候选。_


## 三、已登记映射的本窗口复验（0）

_这些关系已在主注册表登记，只用于观察当前样本是否仍支持既有映射；它们不是新的未知字段候选，也不能再次提交为新定案。_

_本轮没有已登记关系进入复验窗口。_


## 四、L4 存疑候选（0）

_本轮无 L4 候选。_


## 五、已证伪护栏命中（被拦截的伪结论候选）（0）

_本轮无护栏命中（未产出与已证伪结论冲突的候选）。_


## 六、主动方法候选（不直接定案）（97）

_候选可能来自稳健相关、仿射公式、逐股时间序列或字段标签线索；每项保留样本日期和来源，仍需人工复核并以独立证据终判。_

| 左字段 | 右字段 | 方法 | 样本 | 日期 | 来源 | 证据摘要 |
|:--|:--|:--|--:|:--|:--|:--|
| `ulist239.f63` | `eltdx.shortline.open_volume_ratio` | robust_correlation, per_stock_time_series | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.3593, Spearman=0.7008, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.open_volume_hand` | robust_correlation, per_stock_time_series | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.4223, Spearman=0.8273, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.open_turnover_z` | robust_correlation, per_stock_time_series | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.3901, Spearman=0.6014, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.open_prev_amount_ratio` | robust_correlation, per_stock_time_series | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.3458, Spearman=0.7157, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.open_amount` | robust_correlation, per_stock_time_series | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.8976, Spearman=0.9734, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.open_amount_yuan` | robust_correlation, per_stock_time_series | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.8976, Spearman=0.9734, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.open_amount_raw` | robust_correlation, per_stock_time_series | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.8976, Spearman=0.9734, LOO稳号=True |
| `ulist239.f63` | `fuyao.auction_final.auction_yesterday_ratio_pct` | robust_correlation, per_stock_time_series | 179 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.3484, Spearman=0.7214, LOO稳号=True |
| `ulist239.f63` | `fuyao.auction_final.auction_volume` | robust_correlation, per_stock_time_series | 179 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.4173, Spearman=0.8218, LOO稳号=True |
| `ulist239.f63` | `fuyao.auction_final.auction_amount` | robust_correlation, per_stock_time_series | 177 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.895, Spearman=0.9758, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.main_net_buy_hands` | robust_correlation, per_stock_time_series | 158 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.4205, Spearman=0.8327, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.main_net_buy_amount` | robust_correlation, per_stock_time_series | 158 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.9022, Spearman=0.9716, LOO稳号=True |
| `ulist239.f63` | `zhb.full.main_net_buy_hands` | robust_correlation, per_stock_time_series | 158 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.4205, Spearman=0.8327, LOO稳号=True |
| `ulist239.f63` | `zhb.full.main_net_buy_amount` | robust_correlation, per_stock_time_series | 158 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.9022, Spearman=0.9716, LOO稳号=True |
| `ulist239.f63` | `tencent[85]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.7111, Spearman=0.6131, LOO稳号=True |
| `ulist239.f63` | `tencent[79]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.3489, Spearman=0.6937, LOO稳号=True |
| `ulist239.f63` | `tencent[75]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.3429, Spearman=0.7198, LOO稳号=True |
| `ulist239.f63` | `tencent[71]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.3138, Spearman=0.6891, LOO稳号=True |
| `ulist239.f63` | `tencent[70]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.3702, Spearman=0.6747, LOO稳号=True |
| `ulist239.f63` | `tencent[62]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.3337, Spearman=0.691, LOO稳号=True |
| `ulist239.f63` | `tencent[59]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.1774, Spearman=0.61, LOO稳号=True |
| `ulist239.f63` | `tencent[58]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.513, Spearman=0.9192, LOO稳号=True |
| `ulist239.f63` | `tencent[57]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.8846, Spearman=0.9633, LOO稳号=True |
| `ulist239.f63` | `tencent[45]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.5201, Spearman=0.7803, LOO稳号=True |
| `ulist239.f63` | `tencent[44]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.5435, Spearman=0.7905, LOO稳号=True |
| `ulist239.f63` | `tencent[37]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.8846, Spearman=0.9633, LOO稳号=True |
| `ulist239.f63` | `sina[9]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | sina, ulist239 | Pearson=0.8846, Spearman=0.9633, LOO稳号=True |
| `ulist239.f63` | `sina[8]` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | sina, ulist239 | Pearson=0.2495, Spearman=0.664, LOO稳号=True |
| `ulist239.f63` | `fuyao.snapshot.volume` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.2495, Spearman=0.664, LOO稳号=True |
| `ulist239.f63` | `fuyao.snapshot.turnover` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.8846, Spearman=0.9633, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.volume` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.2495, Spearman=0.664, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.turnover` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.8846, Spearman=0.9633, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.tradable_a_market_cap` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.5435, Spearman=0.7905, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.market_cap` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.5201, Spearman=0.7803, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.change_rate_ytd` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.3301, Spearman=0.686, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.change_rate_day60` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.3149, Spearman=0.6901, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.change_rate_day20` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.4031, Spearman=0.6762, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.change_rate_day120` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.3735, Spearman=0.7663, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.prev_amount` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.8319, Spearman=0.9431, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.free_float_market_value` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.7279, Spearman=0.7367, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.float_market_value` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.5435, Spearman=0.7905, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.beta_60d` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=-0.4809, Spearman=-0.6411, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.total_hand` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.2495, Spearman=0.664, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.outer_disc` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.2449, Spearman=0.6622, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.inside_dish` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.2521, Spearman=0.6611, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.current_hand` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.2702, Spearman=0.6981, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.amount_raw` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.574, Spearman=0.9633, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.amount` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.8846, Spearman=0.9633, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.active1` | robust_correlation | 200 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.4002, Spearman=0.8998, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.prev_open_volume_hand` | robust_correlation | 199 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.1702, Spearman=0.7739, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.prev_open_amount` | robust_correlation | 199 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.6372, Spearman=0.9279, LOO稳号=True |
| `ulist239.f63` | `tdx.s_vol` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.2515, Spearman=0.6626, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_raw.s_vol` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.2515, Spearman=0.6626, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_raw.b_vol` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.2443, Spearman=0.6632, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_raw.amount` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.8858, Spearman=0.9629, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_full.s_vol` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.2515, Spearman=0.6626, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_full.b_vol` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.2443, Spearman=0.6632, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_full.amount_wan` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.8858, Spearman=0.9629, LOO稳号=True |
| `ulist239.f63` | `tdx.finance_info.gudongrenshu` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.4126, Spearman=0.7114, LOO稳号=True |
| `ulist239.f63` | `tdx.b_vol` | robust_correlation | 198 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tdx, ulist239 | Pearson=0.2443, Spearman=0.6632, LOO稳号=True |
| `ulist239.f63` | `fuyao.auction_final.float_market_cap` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.5655, Spearman=0.7898, LOO稳号=True |
| `ulist239.f63` | `fuyao.auction_final.auction_turnover_pct` | per_stock_time_series | 179 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | 逐股相关=0.889, 方向一致=1.0 |
| `ulist239.f63` | `zhb.stat2.change_30k_bar_ref` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3422, Spearman=0.745, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.change_30k_bar` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3481, Spearman=0.7316, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.change_250k_bar` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3489, Spearman=0.6856, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.amount_2d` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8091, Spearman=0.9275, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.amount_1d` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8349, Spearman=0.9397, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.amount` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8845, Spearman=0.9619, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.unknown_2` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=-0.4942, Spearman=-0.6584, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.employee_count` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.181, Spearman=0.6524, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.change_ytd` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3354, Spearman=0.6872, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.change_60k_bar` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3142, Spearman=0.6932, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.change_60d` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.311, Spearman=0.6892, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.change_20k_bar` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3794, Spearman=0.6433, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.change_20d` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3784, Spearman=0.674, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.cash_reserve_wan` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.1353, Spearman=0.6169, LOO稳号=True |
| `ulist239.f63` | `zhb.full.unknown_2` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=-0.4942, Spearman=-0.6584, LOO稳号=True |
| `ulist239.f63` | `zhb.full.employee_count` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.181, Spearman=0.6524, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_ytd` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3354, Spearman=0.6872, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_60k_bar` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3142, Spearman=0.6932, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_60d` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.311, Spearman=0.6892, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_30k_bar_ref` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3422, Spearman=0.745, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_30k_bar` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3481, Spearman=0.7316, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_250k_bar` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3489, Spearman=0.6856, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_20k_bar` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3794, Spearman=0.6433, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_20d` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.3784, Spearman=0.674, LOO稳号=True |
| `ulist239.f63` | `zhb.full.cash_reserve_wan` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.1353, Spearman=0.6169, LOO稳号=True |
| `ulist239.f63` | `zhb.full.amount_2d` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8091, Spearman=0.9275, LOO稳号=True |
| `ulist239.f63` | `zhb.full.amount_1d` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8349, Spearman=0.9397, LOO稳号=True |
| `ulist239.f63` | `zhb.full.amount` | robust_correlation | 160 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8845, Spearman=0.9619, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.main_net_buy_hands_1d` | robust_correlation | 159 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.1587, Spearman=0.7812, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.main_net_buy_amount_1d` | robust_correlation | 159 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.6145, Spearman=0.9304, LOO稳号=True |
| `ulist239.f63` | `zhb.full.main_net_buy_hands_1d` | robust_correlation | 159 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.1587, Spearman=0.7812, LOO稳号=True |
| `ulist239.f63` | `zhb.full.main_net_buy_amount_1d` | robust_correlation | 159 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.6145, Spearman=0.9304, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.pre_receive_zj` | robust_correlation | 144 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.2139, Spearman=0.6107, LOO稳号=True |
| `ulist239.f63` | `zhb.full.pre_receive_zj` | robust_correlation | 144 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.2139, Spearman=0.6107, LOO稳号=True |
| `ulist239.f63` | `zhb.tipinfo.hg_amount_yi` | robust_correlation | 48 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8648, Spearman=0.7899, LOO稳号=True |

## 七、日期与数据质量告警（530）

- 20261017: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261018: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261031: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261101: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261107: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261114: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261121: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261122: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261123: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261128: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261129: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261201: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261015/push2: 采集状态 failed
- 20261015/em_kline_f61: 采集状态 partial
- 20261015/em_fund_flow: 采集状态 partial
- 20261015/ulist239: 采集状态 failed
- 20261015/ftshare: 采集状态 failed
- 20261015/clist: 采集状态 partial
- 20261015/slist: 采集状态 failed
- 20261015/news_wscn_cctv: 采集状态 partial
- 20261015/st_list: 采集状态 partial
- 20261015/clist: 来源状态为 partial，样本按部分快照参与
- 20261015/clist: 没有可用记录，快照跳过
- 20261015/cls: 没有可用记录，快照跳过
- 20261015/cninfo: 没有可用记录，快照跳过
- 20261015/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261015/em_fund_flow: 没有可用记录，快照跳过
- 20261015/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261015/em_kline_f61: 没有可用记录，快照跳过
- 20261015/event_dc: 没有可用记录，快照跳过
- 20261015/ftshare: 来源状态为 failed，快照跳过
- 20261015/kph: 没有可用记录，快照跳过
- 20261015/macro_dc: 没有可用记录，快照跳过
- 20261015/news_wscn_cctv: 来源状态为 partial，样本按部分快照参与
- 20261015/news_wscn_cctv: 没有可用记录，快照跳过
- 20261015/push2: 来源状态为 failed，快照跳过
- 20261015/push2ex: 没有可用记录，快照跳过
- 20261015/reports: 没有可用记录，快照跳过
- 20261015/research_sina: 没有可用记录，快照跳过
- 20261015/slist: 来源状态为 failed，快照跳过
- 20261015/st_list: 来源状态为 partial，样本按部分快照参与
- 20261015/st_list: 没有可用记录，快照跳过
- 20261015/tdx_f10_more: 没有可用记录，快照跳过
- 20261015/ulist239: 来源状态为 failed，快照跳过
- 20261015/zhb: 来源有效交易日 20261014 不在本轮行情交易日窗口，快照跳过
- 20261016/ftshare: 采集状态 failed
- 20261016/sse_e_interaction: 采集状态 partial
- 20261016/ftshare: 来源状态为 failed，快照跳过
- 20261016/sse_e_interaction: 来源状态为 partial，样本按部分快照参与
- 20261016/tdx_f10_more: 没有可用记录，快照跳过
- 20261019/zhb: 采集状态 partial
- 20261019/em_kline_f61: 采集状态 partial
- 20261019/em_fund_flow: 采集状态 partial
- 20261019/ulist239: 采集状态 failed
- 20261019/ftshare: 采集状态 failed
- 20261019/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261019/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261019/em_kline_f61: 没有可用记录，快照跳过
- 20261019/ftshare: 来源状态为 failed，快照跳过
- 20261019/tdx_f10: 没有可用记录，快照跳过
- 20261019/tdx_f10_more: 没有可用记录，快照跳过
- 20261019/ulist239: 来源状态为 failed，快照跳过
- 20261019/zhb: 来源状态为 partial，样本按部分快照参与
- 20261020/zhb: 采集状态 partial
- 20261020/push2: 采集状态 partial
- 20261020/em_kline_f61: 采集状态 partial
- 20261020/em_fund_flow: 采集状态 partial
- 20261020/ulist239: 采集状态 failed
- 20261020/clist: 采集状态 partial
- 20261020/slist: 采集状态 failed
- 20261020/st_list: 采集状态 partial
- 20261020/clist: 来源状态为 partial，样本按部分快照参与
- 20261020/clist: 没有可用记录，快照跳过
- 20261020/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261020/em_fund_flow: 没有可用记录，快照跳过
- 20261020/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261020/em_kline_f61: 没有可用记录，快照跳过
- 20261020/push2: 来源状态为 partial，样本按部分快照参与
- 20261020/slist: 来源状态为 failed，快照跳过
- 20261020/st_list: 来源状态为 partial，样本按部分快照参与
- 20261020/st_list: 没有可用记录，快照跳过
- 20261020/tdx_f10: 没有可用记录，快照跳过
- 20261020/tdx_f10_more: 没有可用记录，快照跳过
- 20261020/ulist239: 来源状态为 failed，快照跳过
- 20261020/zhb: 来源状态为 partial，样本按部分快照参与
- 20261021/zhb: 采集状态 partial
- 20261021/push2: 采集状态 failed
- 20261021/axdata: 采集状态 failed
- 20261021/em_kline_f61: 采集状态 partial
- 20261021/em_fund_flow: 采集状态 partial
- 20261021/ulist239: 采集状态 failed
- 20261021/clist: 采集状态 partial
- 20261021/slist: 采集状态 failed
- 20261021/st_list: 采集状态 partial
- 20261021/axdata: 来源状态为 failed，快照跳过
- 20261021/clist: 来源状态为 partial，样本按部分快照参与
- 20261021/clist: 没有可用记录，快照跳过
- 20261021/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261021/em_fund_flow: 没有可用记录，快照跳过
- 20261021/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 另有 430 条告警，详见同名 JSON 报告。

---

> 数据来源：通达信 / 项目字段对撞体系。以上为方法论梳理，不构成投资建议。

## 来源身份状态（不参与字段语义定案）

_FTShare 公共 REST 接口已进入日常采集；官方字段契约作为语义锚，底层数据提供方仍未确认。与其匹配的强候选列在 L1-C，不混入独立来源 L1。_
_旧私有托管 MCP 采集器已退役，历史样本仅供 `--all` / `--exploratory` 追溯。_

## 官方契约锚候选 L1-C（0）

_L1-C 使用逐字段审定的官方接口契约语义作锚，并满足多日数值匹配门槛；仅当该接口底层数据来源独立性未确认时才列入此处，不属于独立来源 L1，也不自动定案。_

_本轮无达到多日门槛的官方契约锚候选。_

## 字段时效与来源日期证据

_字段语义关系和来源日期可信度分开记录。`source_dates_confirmed` 表示两侧入选样本都有来源或记录级日期；`semantic_only_date_unconfirmed` 只支持缓变/静态字段的语义关系，不证明数据新鲜度或具体有效日期；`same_source_dates_inferred` 表示字段通过同一来源、同一证券行内已验证日期锚继承日期，不能外推到其他响应或来源；`cross_source_dates_inferred` 表示日期通过独立、已确认日期的来源对同股同日精确值交叉推断，并不代表目标源自身提供了日期。未分类字段按来源日期严格门控。_

策略状态：`ok`；逐源分类字段 81，保守默认未分类字段 1319。L1/L1-C 日期证据：来源日期已确认 0 条，同源行日期见证推断 0 条，跨源值见证推断 0 条，仅语义证据且日期未确认 0 条，其他日期未确认 0 条。

| 同源行日期锚 | 来源 | 行数 | 确认 | 冲突 | 无效锚 | 覆盖字段样本 |
|:--|:--|--:|--:|--:|--:|--:|
| `row_date_witnesses` | `东财-ulist239(np/get)` | 140 | 140 | 0 | 0 | 33600 |
| `row_timestamp_witnesses` | `东财-push2(stock/get)` | 287 | 287 | 0 | 0 | 32718 |
| `row_timestamp_witnesses` | `东财-ulist239(np/get)` | 200 | 200 | 0 | 0 | 47940 |
| `row_timestamp_witnesses` | `开盘啦(kpl_limit_up_detail)` | 2073 | 2073 | 0 | 0 | 69732 |

| 日期见证关系 | 结果 | 交易日 | 精确样本 | 非零精确样本 | 不同非零值 | 证据 SHA-256 |
|:--|:--|--:|--:|--:|--:|:--|
| `tdx.quote_raw.ask1_vol <- tencent[20]` | thresholds_not_met | 23 | 495/498 | 467/469 | 301 | `9f488224d9a95673bf751451c47a3fd1ae05090b51cf090dc014d66818252d69` |
| `tdx.quote_raw.bid1_vol <- tencent[10]` | thresholds_not_met | 23 | 494/498 | 473/476 | 299 | `9f488224d9a95673bf751451c47a3fd1ae05090b51cf090dc014d66818252d69` |

_本轮 L1/L1-C 没有仅凭静态或缓变字段、且来源日期未确认的关系。_

## 来源字段覆盖与碰撞参与

_窗口字段值样本是经日期筛选、重复折叠和快照择优后载入的非空值；右侧比较次数另受字段类型及来源规则筛选。官方契约字段须有逐字段审定证据，契约语义本身不证明底层数据来源独立。_

| 来源 | 已确认字段 | 契约已确认 | 契约锚 | 独立锚 | L1-C 锚 | 窗口字段 / 字段值样本 / 交易日 |
|:--|--:|--:|--:|--:|--:|--:|
| axdata | 34 | 0 | 0 | 0 | 0 | 34 / 13886 / 26 |
| clist | 29 | 8 | 8 | 29 | 0 | 30 / 69300 / 10 |
| cls | 10 | 2 | 2 | 10 | 0 | 5 / 6500 / 0 |
| cninfo | 10 | 4 | 4 | 10 | 0 | 0 / 0 / 0 |
| datacenter | 71 | 24 | 24 | 71 | 0 | 0 / 0 / 0 |
| eltdx | 290 | 216 | 216 | 290 | 0 | 116 / 29784 / 27 |
| em_fund_flow | 15 | 0 | 0 | 15 | 0 | 15 / 3195 / 11 |
| em_hot | 39 | 0 | 0 | 39 | 0 | 0 / 0 / 0 |
| em_kline_f61 | 12 | 1 | 1 | 12 | 0 | 2 / 400 / 10 |
| etf | 16 | 11 | 11 | 16 | 0 | 14 / 136098 / 21 |
| event_dc | 88 | 86 | 86 | 88 | 0 | 158 / 738075 / 25 |
| exchange | 16 | 11 | 11 | 16 | 0 | 0 / 0 / 0 |
| ftshare | 6 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| ftshare_rest | 32 | 31 | 31 | 0 | 31 | 32 / 15240 / 24 |
| fuyao | 137 | 120 | 120 | 137 | 0 | 35 / 15689 / 26 |
| kph | 21 | 0 | 0 | 21 | 0 | 15 / 9990 / 7 |
| kpl | 20 | 1 | 1 | 20 | 0 | 28 / 69732 / 27 |
| market_sources | 138 | 3 | 0 | 0 | 0 | 51 / 223578 / 30 |
| news_wscn_cctv | 1 | 1 | 0 | 0 | 0 | 2 / 596 / 0 |
| push2 | 90 | 17 | 17 | 90 | 0 | 114 / 32718 / 16 |
| push2ex | 41 | 3 | 3 | 41 | 0 | 20 / 40004 / 24 |
| reports | 43 | 0 | 0 | 43 | 0 | 49 / 1078 / 0 |
| research_sina | 3 | 3 | 0 | 0 | 0 | 6 / 9702 / 0 |
| sina | 34 | 0 | 0 | 34 | 0 | 39 / 18630 / 27 |
| sina_extended | 6 | 3 | 3 | 6 | 0 | 4 / 2000 / 25 |
| slist | 5 | 0 | 0 | 5 | 0 | 1 / 200 / 10 |
| sse_e_interaction | 16 | 11 | 11 | 16 | 0 | 8 / 2072 / 0 |
| st_list | 0 | 0 | 0 | 0 | 0 | 6 / 25974 / 15 |
| tdx | 299 | 165 | 165 | 299 | 0 | 142 / 35472 / 27 |
| tencent | 84 | 0 | 0 | 84 | 0 | 88 / 47466 / 27 |
| ulist239 | 85 | 4 | 4 | 85 | 0 | 240 / 47940 / 10 |
| zhb | 246 | 26 | 26 | 246 | 0 | 130 / 47053 / 21 |

| 来源 | 破解目标 | 比较字段 | 作目标比较 | 作右侧比较 | L1-C 锚比较 | L1 / L1-C / L4 关系 | 方法候选涉及 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| axdata | 0 | 31 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| clist | 0 | 24 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| cls | 0 | 2 | 0 | 1 | 0 | 0 / 0 / 0 | 0 |
| cninfo | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| datacenter | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| eltdx | 0 | 92 | 0 | 77 | 0 | 0 / 0 / 0 | 20 |
| em_fund_flow | 0 | 14 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| em_hot | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| em_kline_f61 | 0 | 1 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| etf | 0 | 7 | 0 | 2 | 0 | 0 / 0 / 0 | 0 |
| event_dc | 0 | 84 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| exchange | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ftshare | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ftshare_rest | 0 | 28 | 0 | 50 | 50 | 0 / 0 / 0 | 8 |
| fuyao | 0 | 28 | 0 | 26 | 0 | 0 / 0 / 0 | 7 |
| kph | 0 | 10 | 0 | 9 | 0 | 0 / 0 / 0 | 0 |
| kpl | 0 | 21 | 0 | 26 | 0 | 0 / 0 / 0 | 0 |
| market_sources | 1 | 44 | 25 | 0 | 0 | 0 / 0 / 0 | 0 |
| news_wscn_cctv | 0 | 1 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| push2 | 0 | 90 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| push2ex | 0 | 15 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| reports | 0 | 27 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| research_sina | 0 | 2 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| sina | 0 | 34 | 0 | 31 | 0 | 0 / 0 / 0 | 2 |
| sina_extended | 0 | 4 | 0 | 3 | 0 | 0 / 0 / 0 | 0 |
| slist | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| sse_e_interaction | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| st_list | 0 | 4 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| tdx | 0 | 129 | 0 | 133 | 0 | 0 / 0 / 0 | 9 |
| tencent | 0 | 77 | 0 | 73 | 0 | 0 / 0 / 0 | 12 |
| ulist239 | 1 | 170 | 507 | 0 | 0 | 0 / 0 / 0 | 97 |
| zhb | 0 | 115 | 0 | 101 | 0 | 0 / 0 / 0 | 39 |

## 来源/接口重叠审阅（不自动停采）

此处按**完整规范路径**和来源实际日期对齐比较已采值，单独呈现同家族、不同仓库或血缘未明来源的重叠。数值一致只说明观测范围内的路径等价候选，不证明底层提供方相同、字段语义相同或整条路由可删除。只有接口字段覆盖、唯一字段、备用关系和复验策略均核实后，才可调整采集路由。
来源对 24 组；保留详情 24 组；路径身份歧义 13 项；采集自动停用：否。

| 来源 A / 仓库 | 来源 B / 仓库 | 血缘关系 | 观测关系 | 共同路径 | 强匹配路径 | 失配路径/失配样本/近似样本/未对齐样本 | A/B 独有路径 | 强匹配完整路径样例 |
|:--|:--|:--|:--|--:|--:|--:|:--|:--|
| `sina` / https://github.com/shidenggui/easyquotation | `tencent` / https://github.com/shidenggui/easyquotation | different_confirmed_provider_families | observed_value_differences | 39 | 1 | 38/17503/4379/0 | 0/49 | `[3]` |
| `em_fund_flow` / https://github.com/fleetinglife/levistock | `ulist239` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | insufficient_aligned_evidence | 15 | 0 | 0/0/0/3000 | 0/225 | — |
| `em_fund_flow` / https://github.com/fleetinglife/levistock | `push2` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | insufficient_aligned_evidence | 15 | 0 | 0/0/0/3000 | 0/99 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `push2ex` / https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | insufficient_aligned_evidence | 8 | 0 | 0/0/0/12124 | 43/12 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | provider_relation_unconfirmed | insufficient_aligned_evidence | 4 | 0 | 0/0/0/128 | 47/138 | — |
| `push2ex` / https://github.com/fleetinglife/levistock | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/50 | 17/139 | — |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `push2ex` / https://github.com/fleetinglife/levistock | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/3418 | 25/17 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `push2ex` / https://github.com/fleetinglife/levistock | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/1824 | 12/17 | — |
| `ftshare_rest` / — | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | provider_relation_unconfirmed | insufficient_aligned_evidence | 3 | 0 | 0/0/0/834 | 29/139 | — |
| `ftshare_rest` / — | `push2ex` / https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | insufficient_aligned_evidence | 2 | 0 | 0/0/0/44 | 30/18 | — |
| `push2ex` / https://github.com/fleetinglife/levistock | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | different_confirmed_provider_families | insufficient_aligned_evidence | 1 | 0 | 0/0/0/12 | 19/129 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `sina_extended` / https://github.com/mpquant/Ashare | different_confirmed_provider_families | insufficient_aligned_evidence | 1 | 0 | 0/0/0/6 | 14/3 | — |
| `ftshare_rest` / — | `sina_extended` / https://github.com/mpquant/Ashare | provider_relation_unconfirmed | insufficient_aligned_evidence | 1 | 0 | 0/0/0/480 | 31/3 | — |
| `ftshare_rest` / — | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | insufficient_aligned_evidence | 1 | 0 | 0/0/0/96 | 31/50 | — |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | observed_value_differences | 16 | 0 | 1/5/0/1635 | 12/35 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | observed_value_differences | 3 | 0 | 1/5/0/1530 | 12/48 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | different_confirmed_provider_families | observed_value_differences | 3 | 0 | 1/12/0/0 | 12/25 | — |
| `ftshare_rest` / — | `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | observed_value_differences | 2 | 0 | 1/21/0/0 | 30/26 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | provider_relation_unconfirmed | observed_value_differences | 1 | 0 | 1/4/0/57 | 50/129 | — |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | different_confirmed_provider_families | observed_value_differences | 1 | 0 | 1/10/0/0 | 27/129 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | different_confirmed_provider_families | observed_value_differences | 1 | 0 | 1/2/0/0 | 14/129 | — |
| `ftshare_rest` / — | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | provider_relation_unconfirmed | observed_value_differences | 1 | 0 | 1/204/0/0 | 31/129 | — |
| `ftshare_rest` / — | `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | observed_value_differences | 4 | 0 | 3/18/6/0 | 28/11 | — |
| `push2` / https://github.com/fleetinglife/levistock | `ulist239` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | observed_value_differences | 113 | 0 | 107/21119/4/600 | 1/127 | — |

强匹配路径不得有值失配、未对齐样本或低信息常量，并达到每条路径至少 5 个信息样本、3 个不同样本日期、3 只证券；宽松舍入窗口只列为独立近似样本数，不计强匹配；该筛选只产生路由复核候选，不取代现有接口专用退出和复验规则。

## AxData 每日接口核验

> 此处汇总采集目录已保存的本地证据，不发起网络请求、不改变注册表状态；AxData 是多源框架，不作为独立字段锚。

### AxData

窗口内有 30 个唯一数据日的轮验记录；重复目录合并 0 条。
静态接口队列：257 个接口，3343 个字段出现项，低于 E3 的字段出现项 3343；当前主动探针白名单 `tencent_realtime_snapshot`。
静态候选策略：static review only until route, parameters, date basis, and request safety are approved。

| 数据日 | 轮验状态 | 探针状态 / 请求数 | 来源身份状态 | 短线配对 | KPH/KPL 配对 | 证据文件 |
|:--|:--|:--|:--|--:|--:|:--|
| 20261015 | probe_skipped | skipped_project_counterpart_failed / 0 (字段相同/不同 0/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 0 | — | full |
| 20261016 | already_recorded | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | — | 50 | full |
| 20261019 | sampled | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261020 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | — | — | full |
| 20261021 | sampled | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | — | 45 | full |
| 20261022 | not_eligible | not_run / 0 (字段相同/不同 0/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing | — | — | meta_summary |
| 20261023 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261026 | already_recorded | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | — | — | full |
| 20261028 | sampled | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261029 | sampled | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261030 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | 44 | full |
| 20261102 | sampled | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261103 | sampled | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261104 | sampled | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261105 | sampled | sampled / 1 (字段相同/不同 0/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261106 | already_recorded | sampled / 1 (字段相同/不同 0/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | 30 | full |
| 20261109 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261110 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261112 | already_recorded | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261113 | not_eligible | not_run / 0 (字段相同/不同 0/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing | — | — | meta_summary |
| 20261116 | already_recorded | sampled / 1 (字段相同/不同 16/2) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261117 | already_recorded | sampled / 1 (字段相同/不同 0/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | 34 | full |
| 20261118 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | 38 | full |
| 20261119 | already_recorded | sampled / 1 (字段相同/不同 0/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261120 | not_eligible | not_run / 0 (字段相同/不同 0/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing | — | — | meta_summary |
| 20261124 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | — | — | full |
| 20261125 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: partially_redundant（20 个数据日后复验）；待核 1 字段 | 20 | — | full |
| 20261126 | probe_skipped | endpoint_redundant_until_scheduled_recheck / 0 (字段相同/不同 0/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: partially_redundant（19 个数据日后复验）；待核 1 字段 | 20 | — | full |
| 20261127 | probe_skipped | endpoint_redundant_until_scheduled_recheck / 0 (字段相同/不同 0/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: partially_redundant（18 个数据日后复验）；待核 1 字段 | 20 | — | full |
| 20261130 | probe_skipped | endpoint_redundant_until_scheduled_recheck / 0 (字段相同/不同 0/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: partially_redundant（17 个数据日后复验）；待核 1 字段 | 20 | — | full |

被动逐字段比较中的差异计数（跨本窗口唯一数据日累加，不含原始值）：

| 比较路径 | 相同 | 不同 | 缺失/双方空值 |
|:--|--:|--:|--:|
| `axdata_shortline_vs_eltdx:alignment_status` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:beta_60d` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:code` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:full_code` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:instrument_id` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:limit_status` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:market_id` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:opening_rush` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:pe_ttm` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:previous_trade_date` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:symbol` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:target_trade_date` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:tdx_code` | 0 | 420 | 0 |
| `axdata_shortline_vs_eltdx:open_amount` | 78 | 342 | 0 |
| `axdata_shortline_vs_eltdx:open_volume_hand` | 78 | 342 | 0 |
| `axdata_shortline_vs_eltdx:open_volume_ratio` | 79 | 341 | 0 |
| `axdata_shortline_vs_eltdx:open_prev_amount_ratio` | 95 | 325 | 0 |
| `axdata_shortline_vs_eltdx:auction_prev_volume_ratio` | 109 | 303 | 8 |
| `axdata_shortline_vs_eltdx:open_turnover_z` | 209 | 211 | 0 |
| `kph_limit_up_history_vs_kpl_detail:seal_amount` | 146 | 95 | 0 |
| `kph_limit_up_history_vs_kpl_detail:seal_money` | 146 | 95 | 0 |
| `axdata_shortline_vs_eltdx:open_prev_seal_ratio` | 9 | 20 | 391 |
| `axdata_shortline_vs_eltdx:ladder_level` | 0 | 17 | 403 |
| `axdata_shortline_vs_eltdx:limit_board_text` | 31 | 16 | 373 |
| `axdata_shortline_vs_eltdx:seal_amount` | 416 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_to_amount_ratio` | 416 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_to_float_ratio` | 416 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_prev_ratio` | 28 | 1 | 391 |

### FTShare 退役来源历史记录（显式历史研究）

窗口内保留 3 个唯一数据日的旧元数据；重复目录合并 0 条。

| 数据日 | 历史状态 | 旧接口状态计数 |
|:--|:--|:--|
| 20261015 | ok | pending: 6 |
| 20261016 | ok | pending: 6 |
| 20261019 | ok | pending: 6 |

## 字母字段名语义提示（仅候选）

窗口内观察到 105 条需审阅的字母字段路径：含词义线索 14 条，仅拆词 91 条。
完整逐条记录保存在碰撞 JSON；名称线索清单：`docs/field_verification/20261014/20261014_alphabetic_field_name_inventory.csv`。
> 拼音、英文、缩写和混合拆词只用于检索候选；必须结合原始值、接口定义和独立来源复核，不得据此定案或改写主字典。

| 逐源字段路径 | 状态/审阅范围 | 名称形式与拆词 | 词义线索（非释义） | 样本日期 |
|:--|:--|:--|:--|:--|
| `市场源(market_sources)::market` | verified / verified_metadata_gap | recognized_english_word_candidate: market | 市场 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261127, T:20261130 |
| `东财-push2ex::code` | verified / verified_metadata_gap | recognized_english_word_candidate: code | 代码 | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261127 |
| `东财-push2ex::name` | verified / verified_metadata_gap | recognized_english_word_candidate: name | 名称 | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261127 |
| `市场源(market_sources)::limit_count` | verified / verified_metadata_gap | snake_case_or_mixed: limit count | 涨跌停限制 + 数量/次数 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::plate_limit_up_count` | verified / verified_metadata_gap | snake_case_or_mixed: plate limit up count | 涨跌停限制 + 上/涨 + 数量/次数 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `同花顺-fuyao::snapshot.open_price` | verified / verified_metadata_gap | snake_case_or_mixed: snapshot open price | 开盘 + 价格 | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `reports::count` | verified / verified_metadata_gap | recognized_english_word_candidate: count | 数量/次数 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::lastEmRatingCode` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Code | 最近/上一期 + 代码 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::lastEmRatingName` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Name | 最近/上一期 + 名称 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::lastEmRatingValue` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Value | 最近/上一期 + 值 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::market` | verified / verified_metadata_gap | recognized_english_word_candidate: market | 市场 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::predictLastYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict Last Year Eps | 最近/上一期 + 每股收益 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::predictLastYearPe` | verified / verified_metadata_gap | camel_case_or_mixed: predict Last Year Pe | 最近/上一期 + 市盈率 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `TDX(双命名源)::pre_close` | verified / verified_metadata_gap | snake_case_or_mixed: pre close | 前/预 + 收盘 | T:20261124 |
| `东财-event_dc(可转债列表)::convertible_bonds[].IS_CONVERT_STOCK` | verified / verified_metadata_gap | runtime_tokenization_only: IS CONVERT STOCK | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `东财-event_dc(可转债列表)::convertible_bonds[].RATING` | verified / verified_metadata_gap | runtime_tokenization_only: RATING | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `东财-event_dc(可转债列表)::convertible_bonds[].PBV_RATIO` | verified / verified_metadata_gap | runtime_tokenization_only: PBV RATIO | — | T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `开盘啦(kpl_limit_up_detail)::seal_amount` | verified / verified_metadata_gap | snake_case_or_mixed: seal amount | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `开盘啦(kpl_limit_up_detail)::raw_columns.col_19` | verified / verified_metadata_gap | runtime_tokenization_only: col 19 | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `开盘啦(kpl_limit_up_detail)::seal_amount` | verified / verified_metadata_gap | snake_case_or_mixed: seal amount | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::plate_amount` | verified / verified_metadata_gap | snake_case_or_mixed: plate amount | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::plate_code` | verified / verified_metadata_gap | snake_case_or_mixed: plate code | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::plate_name` | verified / verified_metadata_gap | snake_case_or_mixed: plate name | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `财联社(cls)::content` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: content | — | C:20261016, C:20261019, C:20261020, C:20261022, C:20261023, C:20261026, C:20261028, C:20261029, C:20261031, C:20261102, C:20261103, C:20261104, C:20261105, C:20261107, C:20261108, C:20261109, C:20261110, C:20261112, C:20261116, C:20261117, C:20261118, C:20261119, C:20261124, C:20261125, C:20261126, C:20261127, C:20261130 |
| `财联社(cls)::reading_num` | verified / verified_metadata_gap | snake_case_or_mixed: reading num | — | C:20261016, C:20261019, C:20261020, C:20261022, C:20261023, C:20261026, C:20261028, C:20261029, C:20261031, C:20261102, C:20261103, C:20261104, C:20261105, C:20261107, C:20261108, C:20261109, C:20261110, C:20261112, C:20261116, C:20261117, C:20261118, C:20261119, C:20261124, C:20261125, C:20261126, C:20261127, C:20261130 |
| `财联社(cls)::title` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: title | — | C:20261016, C:20261019, C:20261020, C:20261022, C:20261023, C:20261026, C:20261028, C:20261029, C:20261031, C:20261102, C:20261103, C:20261104, C:20261105, C:20261107, C:20261108, C:20261109, C:20261110, C:20261112, C:20261116, C:20261117, C:20261118, C:20261119, C:20261124, C:20261125, C:20261126, C:20261127, C:20261130 |
| `市场源(market_sources)::big_order_300w_net` | verified / verified_metadata_gap | runtime_tokenization_only: big order 300 w net | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::institution_add` | verified / verified_metadata_gap | runtime_tokenization_only: institution add | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::main_inflow` | verified / verified_metadata_gap | snake_case_or_mixed: main inflow | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::pe_next` | verified / verified_metadata_gap | runtime_tokenization_only: pe next | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::pe_now` | verified / verified_metadata_gap | runtime_tokenization_only: pe now | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::strength` | verified / verified_metadata_gap | runtime_tokenization_only: strength | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::total_value` | verified / verified_metadata_gap | runtime_tokenization_only: total value | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].CLOSE_PRICE` | verified / verified_metadata_gap | runtime_tokenization_only: CLOSE PRICE | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].ISSUE_WAY_EXPLAIN` | verified / verified_metadata_gap | runtime_tokenization_only: ISSUE WAY EXPLAIN | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_REGISTRATION` | verified / verified_metadata_gap | runtime_tokenization_only: IS REGISTRATION | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].MAIN_BUSINESS` | verified / verified_metadata_gap | runtime_tokenization_only: MAIN BUSINESS | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `同花顺-fuyao::snapshot.prev_price` | verified / verified_metadata_gap | snake_case_or_mixed: snapshot prev price | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].LATELY_PRICE` | verified / verified_metadata_gap | runtime_tokenization_only: LATELY PRICE | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::amplitude` | verified / verified_metadata_gap | runtime_tokenization_only: amplitude | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::avg` | verified / verified_metadata_gap | runtime_tokenization_only: avg | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::bid_ask_ratio` | verified / verified_metadata_gap | runtime_tokenization_only: bid ask ratio | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::board` | verified / verified_metadata_gap | runtime_tokenization_only: board | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::listing_date` | verified / verified_metadata_gap | runtime_tokenization_only: listing date | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::name` | verified / verified_metadata_gap | runtime_tokenization_only: name | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::st` | verified / verified_metadata_gap | runtime_tokenization_only: st | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::status` | verified / verified_metadata_gap | runtime_tokenization_only: status | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::symbol` | verified / verified_metadata_gap | runtime_tokenization_only: symbol | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::symbol_id` | verified / verified_metadata_gap | runtime_tokenization_only: symbol id | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `FTShare REST::turnover_rate` | verified / verified_metadata_gap | runtime_tokenization_only: turnover rate | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `ZHB-tdxstat::stat.unknown_2` | verified / verified_metadata_gap | snake_case_or_mixed: stat unknown 2 | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261030, T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261113, T:20261116, T:20261117, T:20261118, T:20261119, T:20261120, T:20261125, T:20261126, T:20261127, T:20261130 |
| `ZHB-tdxstat::stat.unknown_26` | verified / verified_metadata_gap | snake_case_or_mixed: stat unknown 26 | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261030, T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261113, T:20261116, T:20261117, T:20261118, T:20261119, T:20261120, T:20261125, T:20261126, T:20261127, T:20261130 |
| `同花顺-fuyao::auction_final.auction_volume_ratio` | verified / verified_metadata_gap | runtime_tokenization_only: auction volume ratio | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.float_market_cap` | verified / verified_metadata_gap | runtime_tokenization_only: float market cap | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.last_price` | verified / verified_metadata_gap | runtime_tokenization_only: last price | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.open_price` | verified / verified_metadata_gap | runtime_tokenization_only: open price | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.pre_close_price` | verified / verified_metadata_gap | runtime_tokenization_only: pre close price | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_volume` | verified / verified_metadata_gap | runtime_tokenization_only: auction volume | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_price` | verified / verified_metadata_gap | runtime_tokenization_only: auction price | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_amount` | verified / verified_metadata_gap | runtime_tokenization_only: auction amount | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_unmatched` | verified / verified_metadata_gap | runtime_tokenization_only: auction unmatched | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `FTShare REST::pe_ttm` | verified / verified_metadata_gap | runtime_tokenization_only: pe ttm | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].INFO_CODE` | verified / verified_metadata_gap | runtime_tokenization_only: INFO CODE | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `市场源(market_sources)::plate_rotation_matrix.plates[].cells[].value` | verified / verified_metadata_gap | runtime_tokenization_only: value | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261022, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261113, T:20261116, T:20261117, T:20261118, T:20261119, T:20261120, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `TDX-eltdx(适配层)::adjust_mode` | verified / verified_metadata_gap | snake_case_or_mixed: adjust mode | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `TDX-eltdx(适配层)::anchor_date_raw` | verified / verified_metadata_gap | snake_case_or_mixed: anchor date raw | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `TDX-eltdx(适配层)::category` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: category | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `TDX-eltdx(适配层)::period_name` | verified / verified_metadata_gap | snake_case_or_mixed: period name | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `TDX-eltdx(适配层)::sort_by` | verified / verified_metadata_gap | snake_case_or_mixed: sort by | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125, T:20261126, T:20261127, T:20261130 |
| `reports::attachType` | verified / verified_metadata_gap | camel_case_or_mixed: attach Type | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::column` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: column | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::emIndustryCode` | unverified / unverified_semantics | camel_case_or_mixed: em Industry Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::emRatingCode` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::emRatingName` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Name | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::emRatingValue` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Value | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::encodeUrl` | verified / verified_metadata_gap | camel_case_or_mixed: encode Url | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::industryCode` | verified / verified_metadata_gap | camel_case_or_mixed: industry Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::industryName` | verified / verified_metadata_gap | camel_case_or_mixed: industry Name | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::indvInduCode` | verified / verified_metadata_gap | camel_case_or_mixed: indv Indu Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::indvInduName` | verified / verified_metadata_gap | camel_case_or_mixed: indv Indu Name | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::indvIsNew` | verified / verified_metadata_gap | camel_case_or_mixed: indv Is New | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::infoCode` | verified / verified_metadata_gap | camel_case_or_mixed: info Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::newPurchaseDate` | verified / verified_metadata_gap | camel_case_or_mixed: new Purchase Date | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::orgCode` | verified / verified_metadata_gap | camel_case_or_mixed: org Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::orgName` | verified / verified_metadata_gap | camel_case_or_mixed: org Name | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::orgSName` | verified / verified_metadata_gap | camel_case_or_mixed: org S Name | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::orgType` | unverified / unverified_semantics | camel_case_or_mixed: org Type | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::predictNextTwoYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict Next Two Year Eps | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::predictNextYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict Next Year Eps | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::predictThisYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict This Year Eps | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::publishDate` | verified / verified_metadata_gap | camel_case_or_mixed: publish Date | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::ratingChange` | verified / verified_metadata_gap | camel_case_or_mixed: rating Change | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::reportType` | verified / verified_metadata_gap | camel_case_or_mixed: report Type | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::researcher` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: researcher | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::sRatingCode` | verified / verified_metadata_gap | camel_case_or_mixed: s Rating Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::sRatingName` | verified / verified_metadata_gap | camel_case_or_mixed: s Rating Name | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::stockCode` | verified / verified_metadata_gap | camel_case_or_mixed: stock Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::stockName` | verified / verified_metadata_gap | camel_case_or_mixed: stock Name | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::title` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: title | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `TDX(双命名源)::active1` | verified / verified_metadata_gap | runtime_tokenization_only: active 1 | — | T:20261124 |

Markdown 显示前 100 条；其余 5 条完整保留在 JSON。

## 探索候选持续跟踪

研究台账：`collision_research_state.json.gz`；累计历史跟踪候选对 5156，本报告候选对 97，历史复现 97，新发现 0。
台账保留报告引用、证据交易日、来源和碰撞指标；仅供后续研究回看，不会自动改变字段状态、碰撞锚或主字典。新报告只将 `actionable_L1`、L4 和主动方法候选写入待研究队列；已登记关系的复验单独展示，历史跟踪记录不会被删除。

## 候选覆盖、公式与下一步采样

本节用于定位证据缺口和安排后续取样。相关性、公式与样本优先级均为探索候选；不会改变 L1/L1-U 门槛、来源独立性或主字典。

- 未知目标 2 个；其中有方法候选 1 个、无候选 1 个；多候选目标 1 个；有官方契约锚强匹配 0 个、诊断命中 0 个，日期值候选 0 个。
- 方法候选生成 97 条；全局详细项保留 97/500，另按目标字段保留 0 条；完整明细 97 条在 JSON `method_candidate_inventory`；未归档明细 0 条。
- 字段覆盖详情：available；覆盖身份 2173，读取 30 份本地索引。

### 优先处理字段

| 未知字段 | 核验入口 | 当前诊断 | 官方锚强/诊断 | 独立对比/候选数 | 独立锚家族/本源日期 | 建议复核股票 | 最强候选线索 |
|:--|:--|:--|--:|--:|:--|:--|:--|
| `ulist239.f63` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 482 / 97 | 8 家族 / 455 对 / 本源 8 日 | no_shared_stock_holdout | eltdx.shortline.open_volume_ratio (robust_correlation,per_stock_time_series); eltdx.shortline.open_volume_hand (robust_correlation,per_stock_time_series) |
| `market_sources.raw_columns.col_11` | 检查官方锚对撞 | 来源血缘缺口 | 0/0 | 0 / 0 | 0 家族 / 0 对 / 本源 0 日 | — | — |

### 舍入近似数值线索（仅研究，不算 L1/L1-U；0 组）

近似窗口只用于提示复核：需核对双方原始单位、展示精度和来源口径；不得把该命中率当作字段语义结论或注册表写回依据。完整明细在 JSON `candidate_triage.approximate_matches`。

_本轮没有达到近似筛查门槛的关系。_


### 双输入公式候选
本轮未发现通过留出筛选的公式候选；测试组合 0 个。


### 已知映射与已证伪关系的候选校准

- 已登记正向对照：当前窗口有 167 组独立数值关系可评估，156 组被方法候选识别；样本不足 8 组。此计数仅检查方法覆盖，不是准确率。
- 已证伪负向对照：数值关系 0 组，其中仍有方法信号 0 组；这些信号被隔离，不进入普通候选。

### 采集覆盖异常源

- axdata: 20261021, 20261026 ({'failed': 1, 'ok': 25, 'partial': 1})
- baidu: 20261126, 20261127, 20261130 ({'deprecated': 2, 'pending_validation': 24})
- clist: 20261125, 20261126, 20261130 ({'ok': 10, 'partial': 15})
- em_fund_flow: 20261125, 20261126, 20261130 ({'ok': 10, 'partial': 16})
- em_hot: 20261126, 20261127, 20261130 ({'context_only': 25})
- em_kline_f61: 20261125, 20261126, 20261130 ({'ok': 10, 'partial': 16})
- exchange: 20261126, 20261127, 20261130 ({'context_only': 25})
- ftshare: 20261126, 20261127, 20261130 ({'deprecated': 24, 'failed': 3})
- market_sources: 20261026 ({'ok': 26, 'partial': 1})
- news_wscn_cctv: 20261015 ({'ok': 26, 'partial': 1})
- push2: 20261124, 20261125, 20261126 ({'failed': 9, 'ok': 11, 'partial': 5})
- push2ex: 20261130 ({'ok': 26, 'partial': 1})
- slist: 20261125, 20261126, 20261130 ({'failed': 15, 'ok': 10})
- sse_e_interaction: 20261016 ({'ok': 26, 'partial': 1})
- st_list: 20261124, 20261126, 20261130 ({'ok': 15, 'partial': 11})
- tdx: 20261104, 20261105 ({'ok': 25, 'partial': 2})
- ulist239: 20261125, 20261126, 20261130 ({'failed': 17, 'ok': 10})
- zhb: 20261110, 20261112, 20261124 ({'ok': 15, 'partial': 14})

## 低信息与日期语义专项队列

恒空、恒零或当前恒定字段不参与普通碰撞；状态表示当前样本没有区分力，新采样出现有效变化后重新纳入。日期形状只代表值可解析为日期，必须查清业务角色，不能拿字段值代替来源 `as_of_date`。
低信息未知路径 117 项，状态分布 `{'constant_zero': 30, 'all_missing_or_blank': 4, 'constant_value': 83}`。

### 等待新信息的字段

| 完整字段路径 | 状态 | 观测/非空/缺失或空白/不同值 | 样本日期数 | 示例值 |
|:--|:--|--:|--:|:--|
| `tdx.quote_raw.unknown_5` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_6` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_7` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_8` | constant_zero | 20/20/0/1 | 1 | `0` |
| `reports.emIndustryCode` | all_missing_or_blank | 22/0/22/0 | 16 | `` |
| `sina[34]` | constant_zero | 54/54/0/1 | 27 | `0.0000` |
| `sina[35]` | constant_zero | 54/54/0/1 | 27 | `0` |
| `ulist239.f120` | constant_zero | 200/200/0/1 | 10 | `0` |
| `ulist239.f125` | constant_zero | 200/200/0/1 | 10 | `0` |
| `ulist239.f126` | constant_zero | 200/200/0/1 | 10 | `0` |
| `ulist239.f137` | constant_zero | 200/200/0/1 | 10 | `0.0` |
| `ulist239.f138` | constant_zero | 200/200/0/1 | 10 | `0.0` |
| `ulist239.f194` | constant_zero | 200/200/0/1 | 10 | `0` |
| `ulist239.f216` | constant_zero | 200/200/0/1 | 10 | `0` |
| `ulist239.f223` | constant_zero | 200/200/0/1 | 10 | `0` |
| `push2.f123` | constant_zero | 287/287/0/1 | 16 | `0.0` |
| `push2.f124` | constant_zero | 287/287/0/1 | 16 | `0.0` |
| `push2.f125` | constant_zero | 287/287/0/1 | 16 | `0.0` |
| `push2.f134` | constant_zero | 287/287/0/1 | 16 | `0` |
| `event_dc.ipo_calendar[].OPEN_CHANGERATE` | constant_zero | 497/497/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].IS_1YEAR` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].IS_1YEAR_APPLY` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].IS_BALLOT_NUM` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].IS_BEIJING` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].IS_CALENDAR_DATA` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].IS_PROFIT` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].IS_REGISTRATION_NEW` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].IS_UNOPEN` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].PREDICT_ISSUE_PRICE` | constant_zero | 500/500/0/1 | 25 | `0` |
| `event_dc.ipo_calendar[].PREDICT_ISSUE_PRICE2` | constant_zero | 500/500/0/1 | 25 | `0` |
| `tencent[29]` | all_missing_or_blank | 540/0/540/0 | 27 | `` |
| `tencent[55]` | all_missing_or_blank | 540/0/540/0 | 27 | `` |
| `kph.open_time` | constant_zero | 666/666/0/1 | 7 | `0` |
| `kpl.raw_columns.col_03` | all_missing_or_blank | 2043/0/2043/0 | 26 | `` |
| `tdx.quote_raw.decimal_point` | constant_value | 20/20/0/1 | 1 | `2` |
| `reports.orgType` | constant_value | 22/22/0/1 | 16 | `white` |
| `eltdx.limit_ladder.limit_status` | constant_value | 23/23/0/1 | 17 | `sealed` |
| `sina[37]` | constant_value | 54/54/0/1 | 27 | `B` |
| `sina[38]` | constant_value | 54/54/0/1 | 27 | `T` |
| `ulist239.f104` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f105` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f106` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f107` | constant_value | 200/200/0/1 | 10 | `5` |
| `ulist239.f108` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f116` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f117` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f118` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f119` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f121` | constant_value | 200/200/0/1 | 10 | `-` |
| `ulist239.f122` | constant_value | 200/200/0/1 | 10 | `-1` |

_显示前 50 / 共 117 项；完整清单在 JSON。_

日期值候选 1 项；应先查官方定义和完整路径，再确定上市日、记录更新日、报告期、公告/事件日、生效日或来源数据日。

### 日期形状字段待核业务含义

| 完整字段路径 | 日期样本比例 | 编码 | 样本键日期数 | 日期值/来源日/样本日/股票样例 |
|:--|--:|:--|--:|:--|
| `market_sources.plate_rotation_matrix.plates[].cells[].date` | 100.0% | YYYY-MM-DD | 30 | 2026-10-15(来源日=20261015;样本日=T:20261015;股票=801019), 2026-10-15(来源日=20261015;样本日=T:20261015;股票=801031), 2026-10-15(来源日=20261015;样本日=T:20261015;股票=801045), 2026-10-15(来源日=20261015;样本日=T:20261015;股票=801071), 2026-10-15(来源日=20261015;样本日=T:20261015;股票=801081) |

## 候选身份与人工审阅状态

- 候选身份：生成 97 条，唯一候选 97 个，重复身份 0，无效身份 0。
- 审阅台账：可用；当前状态 `complete`；已审 97，待处理 0，覆盖率 100.0%。
- 重复归并组：0；每个成员均保留到代表候选的反向追溯。
- 处置计数：`accepted_for_adjudication` 0；`duplicate_grouped` 0；`insufficient_evidence` 96；`needs_external_evidence` 0；`rejected` 1；`unreviewed` 0。
- `accepted_for_adjudication` 只表示可进入现有证据裁决流程；审阅台账不会修改主字典或字段注册表。

## 报告完整性与审阅范围

- 机器可读完整性：`complete`；方法候选生成 97 条，完整明细保存 97 条，缺失 0 条，多余 0 条，重复 0 条，身份无效 0 条。
- 全量方法候选位于同名 JSON 的 `method_candidate_inventory`；Markdown 的 Top-N 表格是导航摘要，不能代替全量 JSON 审阅。
- 候选审阅数据对账：`complete`；唯一候选 97 个，审阅 97 个，待处理 0 个；人工审阅进度与机器清单完整性分别统计。
- Markdown 未逐行展示、但 JSON 保留的部分：
  - `method_candidate_inventory`：展示 0 / 97，摘要省略 97 条。
  - `candidate_triage.low_information_fields`：展示 50 / 117，摘要省略 67 条。
  - `diagnostics`：展示 100 / 530，摘要省略 430 条。
  - `candidate_review.human_review.reviewed_candidates`：展示 0 / 97，摘要省略 97 条。
- 完整性对账通过；逐目标复核仍须覆盖 JSON 的全部明细，并为每项记录已检查、重复归并、证据不足或需外部核验的处置。
