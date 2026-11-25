# 全源对撞报告（20261126）

> 交易数据窗口配置：全部历史日期（`--all`），行情数据截至 20261125
> 行情窗口：20261015 ~ 20261125（27 个不同交易日）｜字段 1394 个｜样本值 1619752 条
> 新闻/公告自然日窗口：20261015 ~ 20261126
> 主攻目标（unverified）=31｜可审定新候选=0｜首次发现新候选对=0｜已登记关系复验=0｜异号同义 0 / 同号镜像 0

> **规则**：L1 每日需≥18 组有效配对，并至少有5 组信息配对；双方同时为 0 或同时缺失不计命中率，一侧为 0、另一侧非 0 按失配计。信息配对命中率≥90%，且覆盖至少 3 个独立交易日/自然事件日；同一来源族不作为跨源证据；盘中快照不计入 L1。JSON `daily_sample_counts` 与 `daily_informative_sample_counts`分别保留每日有效配对数和 L1 信息配对数。（详见 `COLLISION_RULES.md`）。本引擎只发现、不写字典；新定案经 field_dict.md 订正后由 sanctioned 管线 ingest。

---

## 一、L1 / L1-U 新候选 — 异号同义（跨编号，高价值）(0)

_本轮无异号同义候选。_


## 二、L1 / L1-U 新候选 — 同号镜像（同编号，低优先级）(0)

_本轮无同号镜像候选。_


## 三、已登记映射的本窗口复验（0）

_这些关系已在主注册表登记，只用于观察当前样本是否仍支持既有映射；它们不是新的未知字段候选，也不能再次提交为新定案。_

_本轮没有已登记关系进入复验窗口。_


## 四、L4 存疑候选（14）

| 左字段 | 右字段 | 关系类别 | 证据依据 | 处理进度 | 命中率 | 天数 | 配对数 | 信息配对数 |
|:--|:--|:--|:--|:--|--:|--:|--:|--:|
| `tdx.quote_raw.ask_vol1` | `tencent[20]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 19 |
| `tdx.quote_raw.ask_vol2` | `tencent[22]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 19 |
| `tdx.quote_raw.ask_vol3` | `tencent[24]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 19 |
| `tdx.quote_raw.ask_vol4` | `tencent[26]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 19 |
| `tdx.quote_raw.ask_vol5` | `tencent[28]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 19 |
| `tdx.quote_raw.bid_vol1` | `tencent[10]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 20 |
| `tdx.quote_raw.bid_vol2` | `tencent[12]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 20 |
| `tdx.quote_raw.bid_vol3` | `tencent[14]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 20 |
| `tdx.quote_raw.bid_vol4` | `tencent[16]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 20 |
| `tdx.quote_raw.bid_vol5` | `tencent[18]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 100.00% | 1 | 20 | 20 |
| `tdx.quote_raw.vol` | `push2.f47` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 46.15% | 1 | 13 | 13 |
| `tdx.quote_raw.vol` | `tencent[36]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 45.00% | 1 | 20 | 20 |
| `tdx.quote_raw.vol` | `tencent[6]` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 45.00% | 1 | 20 | 20 |
| `kpl.raw_columns.col_02` | `push2ex.limit_count` | weak_exact_overlap | independent_cross_source_value_comparison | diagnostic_only | 41.56% | 23 | 1292 | 1292 |

## 五、已证伪护栏命中（被拦截的伪结论候选）（0）

_本轮无护栏命中（未产出与已证伪结论冲突的候选）。_


## 六、主动方法候选（不直接定案）（500）

_候选可能来自稳健相关、仿射公式、逐股时间序列或字段标签线索；每项保留样本日期和来源，仍需人工复核并以独立证据终判。_

| 左字段 | 右字段 | 方法 | 样本 | 日期 | 来源 | 证据摘要 |
|:--|:--|:--|--:|:--|:--|:--|
| `ulist239.f63` | `eltdx.shortline.open_volume_ratio` | robust_correlation, per_stock_time_series | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.3608, Spearman=0.705, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.open_volume_hand` | robust_correlation, per_stock_time_series | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.4177, Spearman=0.8244, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.open_turnover_z` | robust_correlation, per_stock_time_series | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.3797, Spearman=0.601, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.open_prev_amount_ratio` | robust_correlation, per_stock_time_series | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.3498, Spearman=0.7265, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.open_amount` | robust_correlation, per_stock_time_series | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.8953, Spearman=0.9764, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.open_amount_yuan` | robust_correlation, per_stock_time_series | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.8953, Spearman=0.9764, LOO稳号=True |
| `ulist239.f63` | `eltdx.quote_snapshot.open_amount_raw` | robust_correlation, per_stock_time_series | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.8953, Spearman=0.9764, LOO稳号=True |
| `ulist239.f63` | `fuyao.auction_final.auction_yesterday_ratio_pct` | robust_correlation, per_stock_time_series | 179 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.3484, Spearman=0.7214, LOO稳号=True |
| `ulist239.f63` | `fuyao.auction_final.auction_volume` | robust_correlation, per_stock_time_series | 179 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.4173, Spearman=0.8218, LOO稳号=True |
| `ulist239.f63` | `fuyao.auction_final.auction_amount` | robust_correlation, per_stock_time_series | 177 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.895, Spearman=0.9758, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.amount` | robust_correlation, per_stock_time_series | 140 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8986, Spearman=0.9634, LOO稳号=True |
| `ulist239.f63` | `zhb.full.amount` | robust_correlation, per_stock_time_series | 140 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8986, Spearman=0.9634, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.main_net_buy_hands` | robust_correlation, per_stock_time_series | 139 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.4156, Spearman=0.8336, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.main_net_buy_amount` | robust_correlation, per_stock_time_series | 139 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8999, Spearman=0.976, LOO稳号=True |
| `ulist239.f63` | `zhb.full.main_net_buy_hands` | robust_correlation, per_stock_time_series | 139 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.4156, Spearman=0.8336, LOO稳号=True |
| `ulist239.f63` | `zhb.full.main_net_buy_amount` | robust_correlation, per_stock_time_series | 139 | T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261117 | ulist239, zhb | Pearson=0.8999, Spearman=0.976, LOO稳号=True |
| `tdx.quote_raw.vol` | `sina[8]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.vol` | `fuyao.snapshot.volume` | robust_correlation, affine_formula | 20 | T:20261124 | fuyao, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.vol` | `ftshare_rest.volume` | robust_correlation, affine_formula | 20 | T:20261124 | ftshare_rest, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.open_amount` | `ftshare_rest.open` | robust_correlation, semantic_label | 20 | T:20261124 | ftshare_rest, tdx | Pearson=0.4721, Spearman=0.6, LOO稳号=True |
| `tdx.quote_raw.cur_vol` | `sina[8]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.9834, Spearman=0.8526, LOO稳号=True |
| `tdx.quote_raw.cur_vol` | `fuyao.snapshot.volume` | robust_correlation, affine_formula | 20 | T:20261124 | fuyao, tdx | Pearson=0.9834, Spearman=0.8526, LOO稳号=True |
| `tdx.quote_raw.cur_vol` | `ftshare_rest.volume` | robust_correlation, affine_formula | 20 | T:20261124 | ftshare_rest, tdx | Pearson=0.9834, Spearman=0.8526, LOO稳号=True |
| `tdx.quote_raw.bid_vol5` | `tencent[18]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol5` | `sina[18]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol4` | `tencent[16]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol4` | `tencent[14]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=0.9856, Spearman=0.702, LOO稳号=True |
| `tdx.quote_raw.bid_vol4` | `sina[16]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol4` | `sina[14]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.9856, Spearman=0.702, LOO稳号=True |
| `tdx.quote_raw.bid_vol3` | `tencent[16]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=0.9856, Spearman=0.702, LOO稳号=True |
| `tdx.quote_raw.bid_vol3` | `tencent[14]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol3` | `sina[16]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.9856, Spearman=0.702, LOO稳号=True |
| `tdx.quote_raw.bid_vol3` | `sina[14]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol2` | `tencent[12]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol2` | `sina[12]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol1` | `tencent[10]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.bid_vol1` | `sina[10]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.ask_vol5` | `tencent[28]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.ask_vol5` | `sina[28]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=0.9996, LOO稳号=True |
| `tdx.quote_raw.ask_vol4` | `tencent[26]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.ask_vol4` | `tencent[24]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=0.985, Spearman=0.8178, LOO稳号=True |
| `tdx.quote_raw.ask_vol4` | `tencent[22]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=0.9858, Spearman=0.8607, LOO稳号=True |
| `tdx.quote_raw.ask_vol4` | `sina[26]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.ask_vol4` | `sina[24]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.985, Spearman=0.8111, LOO稳号=True |
| `tdx.quote_raw.ask_vol4` | `sina[22]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.9858, Spearman=0.8559, LOO稳号=True |
| `tdx.quote_raw.ask_vol3` | `tencent[26]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=0.985, Spearman=0.8178, LOO稳号=True |
| `tdx.quote_raw.ask_vol3` | `tencent[24]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.ask_vol3` | `tencent[20]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=0.9948, Spearman=0.6423, LOO稳号=True |
| `tdx.quote_raw.ask_vol3` | `sina[26]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.985, Spearman=0.8178, LOO稳号=True |
| `tdx.quote_raw.ask_vol3` | `sina[24]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=0.9996, LOO稳号=True |
| `tdx.quote_raw.ask_vol3` | `sina[20]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.9948, Spearman=0.6423, LOO稳号=True |
| `tdx.quote_raw.ask_vol2` | `tencent[26]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=0.9858, Spearman=0.8607, LOO稳号=True |
| `tdx.quote_raw.ask_vol2` | `tencent[22]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.ask_vol2` | `sina[26]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.9858, Spearman=0.8607, LOO稳号=True |
| `tdx.quote_raw.ask_vol2` | `sina[22]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=0.9996, LOO稳号=True |
| `tdx.quote_raw.ask_vol1` | `tencent[24]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=0.9948, Spearman=0.6423, LOO稳号=True |
| `tdx.quote_raw.ask_vol1` | `tencent[20]` | robust_correlation, affine_formula | 20 | T:20261124 | tdx, tencent | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.ask_vol1` | `sina[24]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=0.9948, Spearman=0.6391, LOO稳号=True |
| `tdx.quote_raw.ask_vol1` | `sina[20]` | robust_correlation, affine_formula | 20 | T:20261124 | sina, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.vol` | `push2.f49` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9999, Spearman=0.989, LOO稳号=True |
| `tdx.quote_raw.vol` | `push2.f47` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=1.0, Spearman=1.0, LOO稳号=True |
| `tdx.quote_raw.vol` | `push2.f161` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9999, Spearman=0.9945, LOO稳号=True |
| `tdx.quote_raw.unknown_3` | `push2.f48` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9934, Spearman=0.9396, LOO稳号=True |
| `tdx.quote_raw.unknown_3` | `push2.f142` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9929, Spearman=0.9396, LOO稳号=True |
| `tdx.quote_raw.unknown_3` | `push2.f141` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9962, Spearman=0.956, LOO稳号=True |
| `tdx.quote_raw.unknown_3` | `push2.f136` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9985, Spearman=0.9451, LOO稳号=True |
| `tdx.quote_raw.unknown_3` | `push2.f135` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9976, Spearman=0.956, LOO稳号=True |
| `tdx.quote_raw.open_amount` | `push2.f48` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9934, Spearman=0.9396, LOO稳号=True |
| `tdx.quote_raw.open_amount` | `push2.f142` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9929, Spearman=0.9396, LOO稳号=True |
| `tdx.quote_raw.open_amount` | `push2.f141` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9962, Spearman=0.956, LOO稳号=True |
| `tdx.quote_raw.open_amount` | `push2.f136` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9985, Spearman=0.9451, LOO稳号=True |
| `tdx.quote_raw.open_amount` | `push2.f135` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9976, Spearman=0.956, LOO稳号=True |
| `tdx.quote_raw.cur_vol` | `push2.f85` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9978, Spearman=0.6099, LOO稳号=True |
| `tdx.quote_raw.cur_vol` | `push2.f49` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9977, Spearman=0.6374, LOO稳号=True |
| `tdx.quote_raw.cur_vol` | `push2.f47` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.998, Spearman=0.6264, LOO稳号=True |
| `tdx.quote_raw.cur_vol` | `push2.f161` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9981, Spearman=0.6374, LOO稳号=True |
| `tdx.quote_raw.ask_vol1` | `push2.f84` | robust_correlation, affine_formula | 13 | T:20261124 | push2, tdx | Pearson=0.9929, Spearman=0.7088, LOO稳号=True |
| `ulist239.f63` | `tencent[79]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.3205, Spearman=0.683, LOO稳号=True |
| `ulist239.f63` | `tencent[75]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.314, Spearman=0.7003, LOO稳号=True |
| `ulist239.f63` | `tencent[71]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.2779, Spearman=0.666, LOO稳号=True |
| `ulist239.f63` | `tencent[70]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.3498, Spearman=0.6776, LOO稳号=True |
| `ulist239.f63` | `tencent[62]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.3044, Spearman=0.6736, LOO稳号=True |
| `ulist239.f63` | `tencent[59]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.1569, Spearman=0.607, LOO稳号=True |
| `ulist239.f63` | `tencent[58]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.5092, Spearman=0.9255, LOO稳号=True |
| `ulist239.f63` | `tencent[57]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.8956, Spearman=0.9651, LOO稳号=True |
| `ulist239.f63` | `tencent[45]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.5411, Spearman=0.779, LOO稳号=True |
| `ulist239.f63` | `tencent[44]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.5655, Spearman=0.7898, LOO稳号=True |
| `ulist239.f63` | `tencent[37]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | tencent, ulist239 | Pearson=0.8956, Spearman=0.9651, LOO稳号=True |
| `ulist239.f63` | `sina[9]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | sina, ulist239 | Pearson=0.8956, Spearman=0.9651, LOO稳号=True |
| `ulist239.f63` | `sina[8]` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | sina, ulist239 | Pearson=0.239, Spearman=0.6651, LOO稳号=True |
| `ulist239.f63` | `fuyao.snapshot.volume` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.239, Spearman=0.6651, LOO稳号=True |
| `ulist239.f63` | `fuyao.snapshot.turnover` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | fuyao, ulist239 | Pearson=0.8956, Spearman=0.9651, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.volume` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.239, Spearman=0.6651, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.turnover` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.8956, Spearman=0.9651, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.change_rate_ytd` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.3001, Spearman=0.6693, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.change_rate_day60` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.2793, Spearman=0.6655, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.change_rate_day20` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.385, Spearman=0.6896, LOO稳号=True |
| `ulist239.f63` | `ftshare_rest.change_rate_day120` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | ftshare_rest, ulist239 | Pearson=0.3541, Spearman=0.7612, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.prev_amount` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=0.829, Spearman=0.9408, LOO稳号=True |
| `ulist239.f63` | `eltdx.shortline.beta_60d` | robust_correlation | 180 | T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109 | eltdx, ulist239 | Pearson=-0.4889, Spearman=-0.6523, LOO稳号=True |

_仅显示前 100 / 共 500 条。_


## 七、日期与数据质量告警（462）

- 20261017: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261018: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261031: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261101: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261107: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261114: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261121: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261122: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261123: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261126: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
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
- 20261021/em_kline_f61: 没有可用记录，快照跳过
- 20261021/push2: 来源状态为 failed，快照跳过
- 另有 362 条告警，详见同名 JSON 报告。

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

策略状态：`ok`；逐源分类字段 79，保守默认未分类字段 1315。L1/L1-C 日期证据：来源日期已确认 0 条，同源行日期见证推断 0 条，跨源值见证推断 0 条，仅语义证据且日期未确认 0 条，其他日期未确认 0 条。

| 同源行日期锚 | 来源 | 行数 | 确认 | 冲突 | 无效锚 | 覆盖字段样本 |
|:--|:--|--:|--:|--:|--:|--:|
| `row_date_witnesses` | `东财-ulist239(np/get)` | 120 | 120 | 0 | 0 | 28800 |
| `row_timestamp_witnesses` | `东财-push2(stock/get)` | 247 | 247 | 0 | 0 | 28158 |
| `row_timestamp_witnesses` | `东财-ulist239(np/get)` | 180 | 180 | 0 | 0 | 43140 |
| `row_timestamp_witnesses` | `开盘啦(kpl_limit_up_detail)` | 1365 | 1365 | 0 | 0 | 45660 |

| 日期见证关系 | 结果 | 交易日 | 精确样本 | 非零精确样本 | 不同非零值 | 证据 SHA-256 |
|:--|:--|--:|--:|--:|--:|:--|
| `tdx.quote_raw.ask1_vol <- tencent[20]` | thresholds_not_met | 20 | 435/438 | 412/414 | 272 | `9f488224d9a95673bf751451c47a3fd1ae05090b51cf090dc014d66818252d69` |
| `tdx.quote_raw.bid1_vol <- tencent[10]` | thresholds_not_met | 20 | 434/438 | 413/416 | 269 | `9f488224d9a95673bf751451c47a3fd1ae05090b51cf090dc014d66818252d69` |

_本轮 L1/L1-C 没有仅凭静态或缓变字段、且来源日期未确认的关系。_

## 来源字段覆盖与碰撞参与

_窗口字段值样本是经日期筛选、重复折叠和快照择优后载入的非空值；右侧比较次数另受字段类型及来源规则筛选。官方契约字段须有逐字段审定证据，契约语义本身不证明底层数据来源独立。_

| 来源 | 已确认字段 | 契约已确认 | 契约锚 | 独立锚 | L1-C 锚 | 窗口字段 / 字段值样本 / 交易日 |
|:--|--:|--:|--:|--:|--:|--:|
| axdata | 34 | 0 | 0 | 0 | 0 | 34 / 12270 / 23 |
| clist | 29 | 8 | 8 | 29 | 0 | 30 / 62370 / 9 |
| cls | 9 | 2 | 2 | 9 | 0 | 5 / 5750 / 0 |
| cninfo | 10 | 4 | 4 | 10 | 0 | 0 / 0 / 0 |
| datacenter | 71 | 24 | 24 | 71 | 0 | 0 / 0 / 0 |
| eltdx | 265 | 191 | 191 | 265 | 0 | 116 / 26378 / 24 |
| em_fund_flow | 15 | 0 | 0 | 15 | 0 | 15 / 2895 / 10 |
| em_hot | 39 | 0 | 0 | 39 | 0 | 0 / 0 / 0 |
| em_kline_f61 | 12 | 1 | 1 | 12 | 0 | 2 / 360 / 9 |
| etf | 12 | 7 | 7 | 12 | 0 | 14 / 106082 / 19 |
| event_dc | 88 | 86 | 86 | 88 | 0 | 158 / 647405 / 22 |
| exchange | 12 | 7 | 7 | 12 | 0 | 0 / 0 / 0 |
| ftshare | 6 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| ftshare_rest | 32 | 31 | 31 | 0 | 31 | 32 / 13335 / 21 |
| fuyao | 127 | 110 | 110 | 127 | 0 | 35 / 14489 / 23 |
| kph | 14 | 0 | 0 | 14 | 0 | 15 / 2220 / 4 |
| kpl | 20 | 1 | 1 | 20 | 0 | 28 / 45660 / 24 |
| market_sources | 36 | 3 | 0 | 0 | 0 | 49 / 177186 / 24 |
| news_wscn_cctv | 1 | 1 | 0 | 0 | 0 | 2 / 542 / 0 |
| push2 | 83 | 10 | 10 | 83 | 0 | 114 / 28158 / 14 |
| push2ex | 35 | 1 | 1 | 35 | 0 | 16 / 32128 / 23 |
| reports | 46 | 0 | 0 | 46 | 0 | 49 / 1078 / 0 |
| research_sina | 3 | 3 | 0 | 0 | 0 | 6 / 8778 / 0 |
| sina | 34 | 0 | 0 | 34 | 0 | 39 / 16560 / 24 |
| sina_extended | 6 | 3 | 3 | 6 | 0 | 4 / 1760 / 22 |
| slist | 5 | 0 | 0 | 5 | 0 | 1 / 180 / 9 |
| sse_e_interaction | 12 | 7 | 7 | 12 | 0 | 8 / 1832 / 0 |
| st_list | 0 | 0 | 0 | 0 | 0 | 6 / 24064 / 14 |
| tdx | 280 | 146 | 146 | 280 | 0 | 143 / 31632 / 24 |
| tencent | 84 | 0 | 0 | 84 | 0 | 88 / 42192 / 24 |
| ulist239 | 82 | 4 | 4 | 82 | 0 | 240 / 43140 / 9 |
| zhb | 246 | 26 | 26 | 246 | 0 | 130 / 40182 / 18 |

| 来源 | 破解目标 | 比较字段 | 作目标比较 | 作右侧比较 | L1-C 锚比较 | L1 / L1-C / L4 关系 | 方法候选涉及 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| axdata | 0 | 30 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| clist | 0 | 24 | 0 | 504 | 0 | 0 / 0 / 0 | 0 |
| cls | 0 | 2 | 0 | 28 | 0 | 0 / 0 / 0 | 0 |
| cninfo | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| datacenter | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| eltdx | 0 | 81 | 0 | 389 | 0 | 0 / 0 / 0 | 36 |
| em_fund_flow | 0 | 14 | 0 | 294 | 0 | 0 / 0 / 0 | 0 |
| em_hot | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| em_kline_f61 | 0 | 1 | 0 | 21 | 0 | 0 / 0 / 0 | 0 |
| etf | 1 | 4 | 62 | 51 | 0 | 0 / 0 / 0 | 0 |
| event_dc | 2 | 67 | 994 | 1232 | 0 | 0 / 0 / 0 | 0 |
| exchange | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ftshare | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ftshare_rest | 0 | 26 | 0 | 608 | 608 | 0 / 0 / 0 | 89 |
| fuyao | 0 | 25 | 0 | 600 | 0 | 0 / 0 / 0 | 53 |
| kph | 0 | 10 | 0 | 220 | 0 | 0 / 0 / 0 | 0 |
| kpl | 1 | 21 | 820 | 581 | 0 | 0 / 0 / 1 | 79 |
| market_sources | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| news_wscn_cctv | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| push2 | 1 | 91 | 22 | 1737 | 0 | 0 / 0 / 1 | 305 |
| push2ex | 0 | 12 | 0 | 252 | 0 | 0 / 0 / 1 | 0 |
| reports | 0 | 16 | 0 | 279 | 0 | 0 / 0 / 0 | 0 |
| research_sina | 0 | 2 | 0 | 27 | 0 | 0 / 0 / 0 | 0 |
| sina | 1 | 34 | 810 | 701 | 0 | 0 / 0 / 0 | 144 |
| sina_extended | 0 | 3 | 0 | 69 | 0 | 0 / 0 / 0 | 5 |
| slist | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| sse_e_interaction | 0 | 1 | 0 | 24 | 0 | 0 / 0 / 0 | 0 |
| st_list | 3 | 3 | 48 | 0 | 0 | 0 / 0 / 0 | 0 |
| tdx | 20 | 125 | 10351 | 638 | 0 | 0 / 0 / 13 | 821 |
| tencent | 0 | 77 | 0 | 1768 | 0 | 0 / 0 / 12 | 257 |
| ulist239 | 2 | 170 | 497 | 3091 | 0 | 0 / 0 / 0 | 91 |
| zhb | 0 | 99 | 0 | 490 | 0 | 0 / 0 / 0 | 74 |

## 来源/接口重叠审阅（不自动停采）

此处按**完整规范路径**和来源实际日期对齐比较已采值，单独呈现同家族、不同仓库或血缘未明来源的重叠。数值一致只说明观测范围内的路径等价候选，不证明底层提供方相同、字段语义相同或整条路由可删除。只有接口字段覆盖、唯一字段、备用关系和复验策略均核实后，才可调整采集路由。
来源对 23 组；保留详情 23 组；路径身份歧义 13 项；采集自动停用：否。

| 来源 A / 仓库 | 来源 B / 仓库 | 血缘关系 | 观测关系 | 共同路径 | 强匹配路径 | 失配路径/失配样本/近似样本/未对齐样本 | A/B 独有路径 | 强匹配完整路径样例 |
|:--|:--|:--|:--|--:|--:|--:|:--|:--|
| `sina` / https://github.com/shidenggui/easyquotation | `tencent` / https://github.com/shidenggui/easyquotation | different_confirmed_provider_families | observed_value_differences | 39 | 1 | 38/15542/3900/0 | 0/49 | `[3]` |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | insufficient_aligned_evidence | 16 | 0 | 0/0/0/1321 | 12/33 | — |
| `em_fund_flow` / https://github.com/fleetinglife/levistock | `ulist239` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | insufficient_aligned_evidence | 15 | 0 | 0/0/0/2700 | 0/225 | — |
| `em_fund_flow` / https://github.com/fleetinglife/levistock | `push2` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | insufficient_aligned_evidence | 15 | 0 | 0/0/0/2700 | 0/99 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `push2ex` / https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | insufficient_aligned_evidence | 7 | 0 | 0/0/0/9460 | 42/9 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | provider_relation_unconfirmed | insufficient_aligned_evidence | 4 | 0 | 0/0/0/104 | 45/139 | — |
| `push2ex` / https://github.com/fleetinglife/levistock | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/46 | 13/140 | — |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `push2ex` / https://github.com/fleetinglife/levistock | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/2584 | 25/13 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `push2ex` / https://github.com/fleetinglife/levistock | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/444 | 12/13 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | insufficient_aligned_evidence | 3 | 0 | 0/0/0/370 | 12/46 | — |
| `ftshare_rest` / — | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | provider_relation_unconfirmed | insufficient_aligned_evidence | 3 | 0 | 0/0/0/1254 | 29/140 | — |
| `ftshare_rest` / — | `push2ex` / https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | insufficient_aligned_evidence | 2 | 0 | 0/0/0/38 | 30/14 | — |
| `push2ex` / https://github.com/fleetinglife/levistock | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | different_confirmed_provider_families | insufficient_aligned_evidence | 1 | 0 | 0/0/0/9 | 15/129 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | provider_relation_unconfirmed | insufficient_aligned_evidence | 1 | 0 | 0/0/0/52 | 48/129 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `sina_extended` / https://github.com/mpquant/Ashare | different_confirmed_provider_families | insufficient_aligned_evidence | 1 | 0 | 0/0/0/2 | 14/3 | — |
| `ftshare_rest` / — | `sina_extended` / https://github.com/mpquant/Ashare | provider_relation_unconfirmed | insufficient_aligned_evidence | 1 | 0 | 0/0/0/420 | 31/3 | — |
| `ftshare_rest` / — | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | insufficient_aligned_evidence | 1 | 0 | 0/0/0/84 | 31/48 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | different_confirmed_provider_families | observed_value_differences | 3 | 0 | 1/4/0/0 | 12/25 | — |
| `ftshare_rest` / — | `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | observed_value_differences | 2 | 0 | 1/16/0/0 | 30/26 | — |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | different_confirmed_provider_families | observed_value_differences | 1 | 0 | 1/7/0/0 | 27/129 | — |
| `ftshare_rest` / — | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | provider_relation_unconfirmed | observed_value_differences | 1 | 0 | 1/168/0/0 | 31/129 | — |
| `ftshare_rest` / — | `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | observed_value_differences | 4 | 0 | 3/6/2/0 | 28/11 | — |
| `push2` / https://github.com/fleetinglife/levistock | `ulist239` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | observed_value_differences | 113 | 0 | 107/19007/4/360 | 1/127 | — |

强匹配路径不得有值失配、未对齐样本或低信息常量，并达到每条路径至少 5 个信息样本、3 个不同样本日期、3 只证券；宽松舍入窗口只列为独立近似样本数，不计强匹配；该筛选只产生路由复核候选，不取代现有接口专用退出和复验规则。

## AxData 每日接口核验

> 此处汇总采集目录已保存的本地证据，不发起网络请求、不改变注册表状态；AxData 是多源框架，不作为独立字段锚。

### AxData

窗口内有 27 个唯一数据日的轮验记录；重复目录合并 0 条。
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

被动逐字段比较中的差异计数（跨本窗口唯一数据日累加，不含原始值）：

| 比较路径 | 相同 | 不同 | 缺失/双方空值 |
|:--|--:|--:|--:|
| `axdata_shortline_vs_eltdx:alignment_status` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:beta_60d` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:code` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:full_code` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:instrument_id` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:limit_status` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:market_id` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:opening_rush` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:pe_ttm` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:previous_trade_date` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:symbol` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:target_trade_date` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:tdx_code` | 0 | 360 | 0 |
| `axdata_shortline_vs_eltdx:open_amount` | 65 | 295 | 0 |
| `axdata_shortline_vs_eltdx:open_volume_hand` | 65 | 295 | 0 |
| `axdata_shortline_vs_eltdx:open_volume_ratio` | 65 | 295 | 0 |
| `axdata_shortline_vs_eltdx:open_prev_amount_ratio` | 81 | 279 | 0 |
| `axdata_shortline_vs_eltdx:auction_prev_volume_ratio` | 93 | 261 | 6 |
| `axdata_shortline_vs_eltdx:open_turnover_z` | 181 | 179 | 0 |
| `kph_limit_up_history_vs_kpl_detail:seal_amount` | 146 | 95 | 0 |
| `kph_limit_up_history_vs_kpl_detail:seal_money` | 146 | 95 | 0 |
| `axdata_shortline_vs_eltdx:open_prev_seal_ratio` | 7 | 18 | 335 |
| `axdata_shortline_vs_eltdx:ladder_level` | 0 | 12 | 348 |
| `axdata_shortline_vs_eltdx:limit_board_text` | 25 | 11 | 324 |
| `axdata_shortline_vs_eltdx:seal_amount` | 356 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_to_amount_ratio` | 356 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_to_float_ratio` | 356 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_prev_ratio` | 24 | 1 | 335 |

### FTShare 退役来源历史记录（显式历史研究）

窗口内保留 3 个唯一数据日的旧元数据；重复目录合并 0 条。

| 数据日 | 历史状态 | 旧接口状态计数 |
|:--|:--|:--|
| 20261015 | ok | pending: 6 |
| 20261016 | ok | pending: 6 |
| 20261019 | ok | pending: 6 |

## 字母字段名语义提示（仅候选）

窗口内观察到 108 条需审阅的字母字段路径：含词义线索 18 条，仅拆词 90 条。
完整逐条记录保存在碰撞 JSON；名称线索清单：`docs/field_verification/20261014/20261014_alphabetic_field_name_inventory.csv`。
> 拼音、英文、缩写和混合拆词只用于检索候选；必须结合原始值、接口定义和独立来源复核，不得据此定案或改写主字典。

| 逐源字段路径 | 状态/审阅范围 | 名称形式与拆词 | 词义线索（非释义） | 样本日期 |
|:--|:--|:--|:--|:--|
| `市场源(market_sources)::market` | verified / verified_metadata_gap | recognized_english_word_candidate: market | 市场 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-push2ex::code` | verified / verified_metadata_gap | recognized_english_word_candidate: code | 代码 | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-push2ex::name` | verified / verified_metadata_gap | recognized_english_word_candidate: name | 名称 | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::limit_count` | verified / verified_metadata_gap | snake_case_or_mixed: limit count | 涨跌停限制 + 数量/次数 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::plate_limit_up_count` | verified / verified_metadata_gap | snake_case_or_mixed: plate limit up count | 涨跌停限制 + 上/涨 + 数量/次数 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125 |
| `TDX(双命名源)::cunhuo` | verified / verified_metadata_gap | recognized_pinyin_phrase_candidate: cunhuo | 存货 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX(双命名源)::liudongfuzhai` | verified / verified_metadata_gap | recognized_pinyin_phrase_candidate: liudongfuzhai | 流动负债 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX(双命名源)::zibengongjijin` | verified / verified_metadata_gap | recognized_pinyin_phrase_candidate: zibengongjijin | 资本公积金 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX(双命名源)::zongzichan` | verified / verified_metadata_gap | recognized_pinyin_phrase_candidate: zongzichan | 总资产 | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `同花顺-fuyao::snapshot.open_price` | verified / verified_metadata_gap | snake_case_or_mixed: snapshot open price | 开盘 + 价格 | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `reports::count` | verified / verified_metadata_gap | recognized_english_word_candidate: count | 数量/次数 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::lastEmRatingCode` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Code | 最近/上一期 + 代码 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::lastEmRatingName` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Name | 最近/上一期 + 名称 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::lastEmRatingValue` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Value | 最近/上一期 + 值 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::market` | verified / verified_metadata_gap | recognized_english_word_candidate: market | 市场 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::predictLastYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict Last Year Eps | 最近/上一期 + 每股收益 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::predictLastYearPe` | verified / verified_metadata_gap | camel_case_or_mixed: predict Last Year Pe | 最近/上一期 + 市盈率 | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `TDX(双命名源)::pre_close` | verified / verified_metadata_gap | snake_case_or_mixed: pre close | 前/预 + 收盘 | T:20261124 |
| `东财-event_dc(可转债列表)::convertible_bonds[].IS_CONVERT_STOCK` | verified / verified_metadata_gap | runtime_tokenization_only: IS CONVERT STOCK | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(可转债列表)::convertible_bonds[].RATING` | verified / verified_metadata_gap | runtime_tokenization_only: RATING | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(可转债列表)::convertible_bonds[].PBV_RATIO` | verified / verified_metadata_gap | runtime_tokenization_only: PBV RATIO | — | T:20261119, T:20261124, T:20261125 |
| `开盘啦(kpl_limit_up_detail)::seal_amount` | verified / verified_metadata_gap | snake_case_or_mixed: seal amount | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `开盘啦(kpl_limit_up_detail)::raw_columns.col_19` | verified / verified_metadata_gap | runtime_tokenization_only: col 19 | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `开盘啦(kpl_limit_up_detail)::seal_amount` | verified / verified_metadata_gap | snake_case_or_mixed: seal amount | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::one_word` | unverified / unverified_semantics | snake_case_or_mixed: one word | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::plate_amount` | verified / verified_metadata_gap | snake_case_or_mixed: plate amount | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::plate_code` | verified / verified_metadata_gap | snake_case_or_mixed: plate code | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::plate_name` | verified / verified_metadata_gap | snake_case_or_mixed: plate name | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::popular` | unverified / unverified_semantics | unsegmented_latin_pinyin_or_word: popular | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261118, T:20261124, T:20261125 |
| `财联社(cls)::content` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: content | — | C:20261016, C:20261019, C:20261020, C:20261022, C:20261023, C:20261026, C:20261028, C:20261029, C:20261031, C:20261102, C:20261103, C:20261104, C:20261105, C:20261107, C:20261108, C:20261109, C:20261110, C:20261112, C:20261116, C:20261117, C:20261118, C:20261119, C:20261124, C:20261125 |
| `财联社(cls)::reading_num` | verified / verified_metadata_gap | snake_case_or_mixed: reading num | — | C:20261016, C:20261019, C:20261020, C:20261022, C:20261023, C:20261026, C:20261028, C:20261029, C:20261031, C:20261102, C:20261103, C:20261104, C:20261105, C:20261107, C:20261108, C:20261109, C:20261110, C:20261112, C:20261116, C:20261117, C:20261118, C:20261119, C:20261124, C:20261125 |
| `财联社(cls)::title` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: title | — | C:20261016, C:20261019, C:20261020, C:20261022, C:20261023, C:20261026, C:20261028, C:20261029, C:20261031, C:20261102, C:20261103, C:20261104, C:20261105, C:20261107, C:20261108, C:20261109, C:20261110, C:20261112, C:20261116, C:20261117, C:20261118, C:20261119, C:20261124, C:20261125 |
| `市场源(market_sources)::big_order_300w_net` | unverified / unverified_semantics | runtime_tokenization_only: big order 300 w net | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::institution_add` | unverified / unverified_semantics | runtime_tokenization_only: institution add | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::main_inflow` | verified / verified_metadata_gap | snake_case_or_mixed: main inflow | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::pe_next` | unverified / unverified_semantics | runtime_tokenization_only: pe next | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::pe_now` | unverified / unverified_semantics | runtime_tokenization_only: pe now | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::strength` | verified / verified_metadata_gap | runtime_tokenization_only: strength | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::total_value` | unverified / unverified_semantics | runtime_tokenization_only: total value | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].CLOSE_PRICE` | verified / verified_metadata_gap | runtime_tokenization_only: CLOSE PRICE | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].ISSUE_WAY_EXPLAIN` | verified / verified_metadata_gap | runtime_tokenization_only: ISSUE WAY EXPLAIN | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_REGISTRATION` | verified / verified_metadata_gap | runtime_tokenization_only: IS REGISTRATION | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].MAIN_BUSINESS` | verified / verified_metadata_gap | runtime_tokenization_only: MAIN BUSINESS | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `同花顺-fuyao::snapshot.prev_price` | verified / verified_metadata_gap | snake_case_or_mixed: snapshot prev price | — | T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].LATELY_PRICE` | verified / verified_metadata_gap | runtime_tokenization_only: LATELY PRICE | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::amplitude` | verified / verified_metadata_gap | runtime_tokenization_only: amplitude | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::avg` | verified / verified_metadata_gap | runtime_tokenization_only: avg | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::bid_ask_ratio` | verified / verified_metadata_gap | runtime_tokenization_only: bid ask ratio | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::board` | verified / verified_metadata_gap | runtime_tokenization_only: board | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::listing_date` | verified / verified_metadata_gap | runtime_tokenization_only: listing date | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::name` | verified / verified_metadata_gap | runtime_tokenization_only: name | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::st` | verified / verified_metadata_gap | runtime_tokenization_only: st | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::status` | verified / verified_metadata_gap | runtime_tokenization_only: status | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::symbol` | verified / verified_metadata_gap | runtime_tokenization_only: symbol | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::symbol_id` | verified / verified_metadata_gap | runtime_tokenization_only: symbol id | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::turnover_rate` | verified / verified_metadata_gap | runtime_tokenization_only: turnover rate | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `同花顺-fuyao::auction_final.auction_volume_ratio` | verified / verified_metadata_gap | runtime_tokenization_only: auction volume ratio | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.float_market_cap` | verified / verified_metadata_gap | runtime_tokenization_only: float market cap | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.last_price` | verified / verified_metadata_gap | runtime_tokenization_only: last price | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.open_price` | verified / verified_metadata_gap | runtime_tokenization_only: open price | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.pre_close_price` | verified / verified_metadata_gap | runtime_tokenization_only: pre close price | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_volume` | verified / verified_metadata_gap | runtime_tokenization_only: auction volume | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_price` | verified / verified_metadata_gap | runtime_tokenization_only: auction price | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_amount` | verified / verified_metadata_gap | runtime_tokenization_only: auction amount | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_unmatched` | verified / verified_metadata_gap | runtime_tokenization_only: auction unmatched | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119 |
| `ZHB-tdxstat::stat.unknown_2` | verified / verified_metadata_gap | snake_case_or_mixed: stat unknown 2 | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261030, T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261113, T:20261116, T:20261117, T:20261118, T:20261119, T:20261120, T:20261124 |
| `ZHB-tdxstat::stat.unknown_26` | verified / verified_metadata_gap | snake_case_or_mixed: stat unknown 26 | — | T:20261016, T:20261019, T:20261020, T:20261023, T:20261028, T:20261030, T:20261102, T:20261103, T:20261104, T:20261106, T:20261109, T:20261113, T:20261116, T:20261117, T:20261118, T:20261119, T:20261120, T:20261124 |
| `FTShare REST::pe_ttm` | verified / verified_metadata_gap | runtime_tokenization_only: pe ttm | — | T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].INFO_CODE` | verified / verified_metadata_gap | runtime_tokenization_only: INFO CODE | — | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::rank` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: rank | — | T:20261019, T:20261020, T:20261021, T:20261023, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::adjust_mode` | verified / verified_metadata_gap | snake_case_or_mixed: adjust mode | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::anchor_date_raw` | verified / verified_metadata_gap | snake_case_or_mixed: anchor date raw | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::category` | unverified / unverified_semantics | unsegmented_latin_pinyin_or_word: category | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::period_name` | verified / verified_metadata_gap | snake_case_or_mixed: period name | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::raw_payload` | unverified / unverified_semantics | snake_case_or_mixed: raw payload | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::sort_by` | unverified / unverified_semantics | snake_case_or_mixed: sort by | — | T:20261015, T:20261016, T:20261019, T:20261020, T:20261021, T:20261023, T:20261026, T:20261028, T:20261029, T:20261030, T:20261102, T:20261103, T:20261104, T:20261105, T:20261106, T:20261109, T:20261110, T:20261112, T:20261116, T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `reports::attachType` | verified / verified_metadata_gap | camel_case_or_mixed: attach Type | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::column` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: column | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::emIndustryCode` | unverified / unverified_semantics | camel_case_or_mixed: em Industry Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::emRatingCode` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Code | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::emRatingName` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Name | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::emRatingValue` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Value | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
| `reports::encodeUrl` | conflict / unverified_semantics | camel_case_or_mixed: encode Url | — | C:20261027, C:20261028, C:20261029, C:20261030, C:20261031, C:20261101, C:20261102, C:20261103, C:20261104, C:20261105, C:20261108, C:20261110, C:20261111, C:20261113, C:20261119, C:20261123 |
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

Markdown 显示前 100 条；其余 8 条完整保留在 JSON。

## 探索候选持续跟踪

研究台账：`collision_research_state.json.gz`；累计历史跟踪候选对 5125，本报告候选对 510，历史复现 510，新发现 0。
台账保留报告引用、证据交易日、来源和碰撞指标；仅供后续研究回看，不会自动改变字段状态、碰撞锚或主字典。新报告只将 `actionable_L1`、L4 和主动方法候选写入待研究队列；已登记关系的复验单独展示，历史跟踪记录不会被删除。

## 候选覆盖、公式与下一步采样

本节用于定位证据缺口和安排后续取样。相关性、公式与样本优先级均为探索候选；不会改变 L1/L1-U 门槛、来源独立性或主字典。

- 未知目标 31 个；其中有方法候选 20 个、无候选 11 个；多候选目标 19 个；有官方契约锚强匹配 0 个、诊断命中 0 个，日期值候选 0 个。
- 方法候选生成 977 条；全局详细项保留 500/500，另按目标字段保留 7 条；完整明细 977 条在 JSON `method_candidate_inventory`；未归档明细 0 条。
- 字段覆盖详情：available；覆盖身份 2122，读取 27 份本地索引。

### 优先处理字段

| 未知字段 | 核验入口 | 当前诊断 | 官方锚强/诊断 | 独立对比/候选数 | 独立锚家族/本源日期 | 建议复核股票 | 最强候选线索 |
|:--|:--|:--|--:|--:|:--|:--|:--|
| `tdx.quote_raw.open_amount` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 96 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | ftshare_rest.open (robust_correlation,semantic_label); push2.f48 (robust_correlation,affine_formula) |
| `tdx.quote_raw.unknown_3` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 96 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | push2.f48 (robust_correlation,affine_formula); push2.f142 (robust_correlation,affine_formula) |
| `ulist239.f63` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 453 / 91 | 8 家族 / 428 对 / 本源 7 日 | no_shared_stock_holdout | eltdx.shortline.open_volume_ratio (robust_correlation,per_stock_time_series); eltdx.shortline.open_volume_hand (robust_correlation,per_stock_time_series) |
| `tdx.quote_raw.bid_vol3` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 80 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[16] (robust_correlation,affine_formula); tencent[14] (robust_correlation,affine_formula) |
| `kpl.raw_columns.col_02` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 797 / 79 | 8 家族 / 652 对 / 本源 0 日 | 300788 (4.440154) | tencent[8] (robust_correlation); tencent[76] (robust_correlation) |
| `tdx.quote_raw.ask_vol2` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 71 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[26] (robust_correlation,affine_formula); tencent[22] (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol5` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 64 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[28] (robust_correlation,affine_formula); sina[28] (robust_correlation,affine_formula) |
| `tdx.quote_raw.active1` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 52 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[76] (robust_correlation); tencent[75] (robust_correlation) |
| `tdx.quote_raw.active2` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 52 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[76] (robust_correlation); tencent[75] (robust_correlation) |
| `tdx.quote_raw.bid_vol2` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 44 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[12] (robust_correlation,affine_formula); sina[12] (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol3` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 38 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[26] (robust_correlation,affine_formula); tencent[24] (robust_correlation,affine_formula) |
| `tdx.quote_raw.bid_vol4` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 33 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[16] (robust_correlation,affine_formula); tencent[14] (robust_correlation,affine_formula) |
| `tdx.quote_raw.cur_vol` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 31 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | sina[8] (robust_correlation,affine_formula); fuyao.snapshot.volume (robust_correlation,affine_formula) |
| `tdx.quote_full.rise_speed` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 30 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[80] (robust_correlation); tencent[47] (robust_correlation) |
| `tdx.quote_raw.bid_vol1` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 29 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[10] (robust_correlation,affine_formula); sina[10] (robust_correlation,affine_formula) |
| `tdx.quote_raw.vol` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 29 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | sina[8] (robust_correlation,affine_formula); fuyao.snapshot.volume (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol1` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 21 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[24] (robust_correlation,affine_formula); tencent[20] (robust_correlation,affine_formula) |
| `tdx.quote_raw.bid_vol5` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 21 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[18] (robust_correlation,affine_formula); sina[18] (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol4` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 519 / 19 | 8 家族 / 418 对 / 本源 0 日 | no_shared_stock_holdout | tencent[26] (robust_correlation,affine_formula); tencent[24] (robust_correlation,affine_formula) |
| `tdx.quote_raw.trading_status` | 检查官方锚对撞 | 单候选，需外部证据 | 0/0 | 519 / 1 | 8 家族 / 418 对 / 本源 0 日 | — | push2.f121 (robust_correlation) |
| `st_list.pct_change` | 检查官方锚对撞 | 来源血缘缺口 | 0/0 | 0 / 0 | 0 家族 / 0 对 / 本源 0 日 | — | — |
| `st_list.price` | 检查官方锚对撞 | 来源血缘缺口 | 0/0 | 0 / 0 | 0 家族 / 0 对 / 本源 0 日 | — | — |
| `st_list.st_type` | 检查官方锚对撞 | 来源血缘缺口 | 0/0 | 0 / 0 | 0 家族 / 0 对 / 本源 0 日 | — | — |
| `etf.etf_sz.fund_category` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 60 / 0 | 7 家族 / 43 对 / 本源 0 日 | — | — |
| `event_dc.ipo_calendar[].CURRENT_ONEWORD_NUM` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 474 / 0 | 8 家族 / 428 对 / 本源 0 日 | — | — |
| `event_dc.ipo_calendar[].PE_TTM` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 474 / 0 | 8 家族 / 428 对 / 本源 0 日 | — | — |
| `sina[36]` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 787 / 0 | 8 家族 / 644 对 / 本源 0 日 | — | — |
| `tdx.quote_raw.server_time` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 51 / 0 | 7 家族 / 36 对 / 本源 0 日 | — | — |
| `tdx.quote_raw.unknown_2` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 519 / 0 | 8 家族 / 418 对 / 本源 0 日 | — | — |
| `push2.f131` | 检查官方锚对撞 | 共同样本不足 | 0/0 | 20 / 0 | 7 家族 / 18 对 / 本源 8 日 | — | — |
| `ulist239.f145` | 检查官方锚对撞 | 共同样本不足 | 0/0 | 19 / 0 | 7 家族 / 18 对 / 本源 7 日 | — | — |

### 舍入近似数值线索（仅研究，不算 L1/L1-U；0 组）

近似窗口只用于提示复核：需核对双方原始单位、展示精度和来源口径；不得把该命中率当作字段语义结论或注册表写回依据。完整明细在 JSON `candidate_triage.approximate_matches`。

_本轮没有达到近似筛查门槛的关系。_


### 补足全局截断的字段候选（7）

| 未知字段 | 候选字段 | 方法 | 样本 | 日期 | 来源 |
|:--|:--|:--|--:|:--|:--|
| `kpl.raw_columns.col_02` | `tencent[8]` | robust_correlation | 17 | T:20261016, T:20261020, T:20261021, T:20261023, T:20261026 | kpl, tencent |
| `tdx.quote_full.rise_speed` | `tencent[80]` | robust_correlation | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.active1` | `tencent[76]` | robust_correlation | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.active2` | `tencent[76]` | robust_correlation | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.ask_vol1` | `tencent[86]` | affine_formula | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.ask_vol2` | `tencent[9]` | robust_correlation | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.trading_status` | `push2.f121` | robust_correlation | 13 | T:20261124 | push2, tdx |

### 双输入公式候选
本轮未发现通过留出筛选的公式候选；测试组合 0 个。


### 已知映射与已证伪关系的候选校准

- 已登记正向对照：当前窗口有 167 组独立数值关系可评估，157 组被方法候选识别；样本不足 8 组。此计数仅检查方法覆盖，不是准确率。
- 已证伪负向对照：数值关系 0 组，其中仍有方法信号 0 组；这些信号被隔离，不进入普通候选。

### 采集覆盖异常源

- axdata: 20261021, 20261026 ({'failed': 1, 'ok': 22, 'partial': 1})
- baidu: 20261119, 20261124, 20261125 ({'deprecated': 2, 'pending_validation': 21})
- clist: 20261119, 20261124, 20261125 ({'ok': 9, 'partial': 13})
- em_fund_flow: 20261119, 20261124, 20261125 ({'ok': 9, 'partial': 14})
- em_hot: 20261119, 20261124, 20261125 ({'context_only': 22})
- em_kline_f61: 20261119, 20261124, 20261125 ({'ok': 9, 'partial': 14})
- exchange: 20261119, 20261124, 20261125 ({'context_only': 22})
- ftshare: 20261119, 20261124, 20261125 ({'deprecated': 21, 'failed': 3})
- market_sources: 20261026 ({'ok': 23, 'partial': 1})
- news_wscn_cctv: 20261015 ({'ok': 23, 'partial': 1})
- push2: 20261119, 20261124, 20261125 ({'failed': 8, 'ok': 9, 'partial': 5})
- slist: 20261119, 20261124, 20261125 ({'failed': 13, 'ok': 9})
- sse_e_interaction: 20261016 ({'ok': 23, 'partial': 1})
- st_list: 20261029, 20261030, 20261124 ({'ok': 14, 'partial': 9})
- tdx: 20261104, 20261105 ({'ok': 22, 'partial': 2})
- ulist239: 20261119, 20261124, 20261125 ({'failed': 15, 'ok': 9})
- zhb: 20261112, 20261124, 20261125 ({'ok': 11, 'partial': 15})

## 低信息与日期语义专项队列

恒空、恒零或当前恒定字段不参与普通碰撞；状态表示当前样本没有区分力，新采样出现有效变化后重新纳入。日期形状只代表值可解析为日期，必须查清业务角色，不能拿字段值代替来源 `as_of_date`。
低信息未知路径 128 项，状态分布 `{'constant_zero': 30, 'all_missing_or_blank': 5, 'constant_value': 93}`。

### 等待新信息的字段

| 完整字段路径 | 状态 | 观测/非空/缺失或空白/不同值 | 样本日期数 | 示例值 |
|:--|:--|--:|--:|:--|
| `tdx.quote_raw.unknown_5` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_6` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_7` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_8` | constant_zero | 20/20/0/1 | 1 | `0` |
| `reports.emIndustryCode` | all_missing_or_blank | 22/0/22/0 | 16 | `` |
| `eltdx.raw_payload` | all_missing_or_blank | 24/0/24/0 | 24 | `` |
| `sina[34]` | constant_zero | 48/48/0/1 | 24 | `0.0000` |
| `sina[35]` | constant_zero | 48/48/0/1 | 24 | `0` |
| `kph.open_time` | constant_zero | 148/148/0/1 | 4 | `0` |
| `ulist239.f120` | constant_zero | 180/180/0/1 | 9 | `0` |
| `ulist239.f125` | constant_zero | 180/180/0/1 | 9 | `0` |
| `ulist239.f126` | constant_zero | 180/180/0/1 | 9 | `0` |
| `ulist239.f137` | constant_zero | 180/180/0/1 | 9 | `0.0` |
| `ulist239.f138` | constant_zero | 180/180/0/1 | 9 | `0.0` |
| `ulist239.f194` | constant_zero | 180/180/0/1 | 9 | `0` |
| `ulist239.f216` | constant_zero | 180/180/0/1 | 9 | `0` |
| `ulist239.f223` | constant_zero | 180/180/0/1 | 9 | `0` |
| `push2.f123` | constant_zero | 247/247/0/1 | 14 | `0.0` |
| `push2.f124` | constant_zero | 247/247/0/1 | 14 | `0.0` |
| `push2.f125` | constant_zero | 247/247/0/1 | 14 | `0.0` |
| `push2.f134` | constant_zero | 247/247/0/1 | 14 | `0` |
| `event_dc.ipo_calendar[].OPEN_CHANGERATE` | constant_zero | 437/437/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].IS_1YEAR` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].IS_1YEAR_APPLY` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].IS_BALLOT_NUM` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].IS_BEIJING` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].IS_CALENDAR_DATA` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].IS_PROFIT` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].IS_REGISTRATION_NEW` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].IS_UNOPEN` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].PREDICT_ISSUE_PRICE` | constant_zero | 440/440/0/1 | 22 | `0` |
| `event_dc.ipo_calendar[].PREDICT_ISSUE_PRICE2` | constant_zero | 440/440/0/1 | 22 | `0` |
| `tencent[29]` | all_missing_or_blank | 480/0/480/0 | 24 | `` |
| `tencent[55]` | all_missing_or_blank | 480/0/480/0 | 24 | `` |
| `kpl.raw_columns.col_03` | all_missing_or_blank | 1335/0/1335/0 | 23 | `` |
| `eltdx.limit_ladder.limit_status` | constant_value | 18/18/0/1 | 14 | `sealed` |
| `tdx.quote_raw.decimal_point` | constant_value | 20/20/0/1 | 1 | `2` |
| `reports.orgType` | constant_value | 22/22/0/1 | 16 | `white` |
| `eltdx.category` | constant_value | 24/24/0/1 | 24 | `沪深A股` |
| `eltdx.sort_by` | constant_value | 24/24/0/1 | 24 | `涨幅` |
| `sina[37]` | constant_value | 48/48/0/1 | 24 | `B` |
| `sina[38]` | constant_value | 48/48/0/1 | 24 | `T` |
| `ulist239.f104` | constant_value | 180/180/0/1 | 9 | `-` |
| `ulist239.f105` | constant_value | 180/180/0/1 | 9 | `-` |
| `ulist239.f106` | constant_value | 180/180/0/1 | 9 | `-` |
| `ulist239.f107` | constant_value | 180/180/0/1 | 9 | `5` |
| `ulist239.f108` | constant_value | 180/180/0/1 | 9 | `-` |
| `ulist239.f116` | constant_value | 180/180/0/1 | 9 | `-` |
| `ulist239.f117` | constant_value | 180/180/0/1 | 9 | `-` |
| `ulist239.f118` | constant_value | 180/180/0/1 | 9 | `-` |

_显示前 50 / 共 128 项；完整清单在 JSON。_

日期值候选 0 项；应先查官方定义和完整路径，再确定上市日、记录更新日、报告期、公告/事件日、生效日或来源数据日。

_本窗口没有达到日期值形状筛查门槛的未知字段。_

## 候选身份与人工审阅状态

- 候选身份：生成 991 条，唯一候选 991 个，重复身份 0，无效身份 0。
- 审阅台账：可用；当前状态 `pending`；已审 93，待处理 898，覆盖率 9.4%。
- 重复归并组：0；每个成员均保留到代表候选的反向追溯。
- 处置计数：`accepted_for_adjudication` 0；`duplicate_grouped` 0；`insufficient_evidence` 62；`needs_external_evidence` 30；`rejected` 1；`unreviewed` 898。
- `accepted_for_adjudication` 只表示可进入现有证据裁决流程；审阅台账不会修改主字典或字段注册表。

## 报告完整性与审阅范围

- 机器可读完整性：`complete`；方法候选生成 977 条，完整明细保存 977 条，缺失 0 条，多余 0 条，重复 0 条，身份无效 0 条。
- 全量方法候选位于同名 JSON 的 `method_candidate_inventory`；Markdown 的 Top-N 表格是导航摘要，不能代替全量 JSON 审阅。
- 候选审阅数据对账：`complete`；唯一候选 991 个，审阅 93 个，待处理 898 个；人工审阅进度与机器清单完整性分别统计。
- Markdown 未逐行展示、但 JSON 保留的部分：
  - `method_candidates`：展示 100 / 500，摘要省略 400 条。
  - `method_candidate_inventory`：展示 0 / 977，摘要省略 977 条。
  - `candidate_triage.low_information_fields`：展示 50 / 128，摘要省略 78 条。
  - `diagnostics`：展示 100 / 462，摘要省略 362 条。
  - `candidate_review.human_review.reviewed_candidates`：展示 0 / 93，摘要省略 93 条。
- 完整性对账通过；逐目标复核仍须覆盖 JSON 的全部明细，并为每项记录已检查、重复归并、证据不足或需外部核验的处置。
