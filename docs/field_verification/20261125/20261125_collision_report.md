# 全源对撞报告（20261125）

> 交易数据窗口配置：近 7 个交易日（`--window`），行情数据截至 20261125
> 行情窗口：20261117 ~ 20261125（7 个不同交易日）｜字段 1387 个｜样本值 356792 条
> 新闻/公告自然日窗口：20261119 ~ 20261125
> 主攻目标（unverified）=35｜可审定新候选=0｜首次发现新候选对=0｜已登记关系复验=0｜异号同义 0 / 同号镜像 0

> **规则**：L1 每日需≥18 组有效配对，并至少有5 组信息配对；双方同时为 0 或同时缺失不计命中率，一侧为 0、另一侧非 0 按失配计。信息配对命中率≥90%，且覆盖至少 3 个独立交易日/自然事件日；同一来源族不作为跨源证据；盘中快照不计入 L1。JSON `daily_sample_counts` 与 `daily_informative_sample_counts`分别保留每日有效配对数和 L1 信息配对数。（详见 `COLLISION_RULES.md`）。本引擎只发现、不写字典；新定案经 field_dict.md 订正后由 sanctioned 管线 ingest。

---

## 一、L1 / L1-U 新候选 — 异号同义（跨编号，高价值）(0)

_本轮无异号同义候选。_


## 二、L1 / L1-U 新候选 — 同号镜像（同编号，低优先级）(0)

_本轮无同号镜像候选。_


## 三、已登记映射的本窗口复验（0）

_这些关系已在主注册表登记，只用于观察当前样本是否仍支持既有映射；它们不是新的未知字段候选，也不能再次提交为新定案。_

_本轮没有已登记关系进入复验窗口。_


## 四、L4 存疑候选（13）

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

## 五、已证伪护栏命中（被拦截的伪结论候选）（0）

_本轮无护栏命中（未产出与已证伪结论冲突的候选）。_


## 六、主动方法候选（不直接定案）（500）

_候选可能来自稳健相关、仿射公式、逐股时间序列或字段标签线索；每项保留样本日期和来源，仍需人工复核并以独立证据终判。_

| 左字段 | 右字段 | 方法 | 样本 | 日期 | 来源 | 证据摘要 |
|:--|:--|:--|--:|:--|:--|:--|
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
| `ulist239.f63` | `zhb.tipinfo.hg_amount_yi` | robust_correlation, affine_formula | 12 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.9976, Spearman=0.7492, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.change_30k_bar_ref` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.5071, Spearman=0.7204, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.change_30k_bar` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.5176, Spearman=0.6977, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.change_250k_bar` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.4677, Spearman=0.6218, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.amount_2d` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.9246, Spearman=0.9477, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.amount_1d` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.9196, Spearman=0.943, LOO稳号=True |
| `ulist239.f63` | `zhb.stat2.amount` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.9189, Spearman=0.949, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.employee_count` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.2151, Spearman=0.7245, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.change_ytd` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.4548, Spearman=0.6712, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.change_60k_bar` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.4181, Spearman=0.7353, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.change_60d` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.42, Spearman=0.7411, LOO稳号=True |
| `ulist239.f63` | `zhb.stat.cash_reserve_wan` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.1619, Spearman=0.7072, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_60k_bar` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.4181, Spearman=0.7353, LOO稳号=True |
| `ulist239.f63` | `zhb.full.change_60d` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.42, Spearman=0.7411, LOO稳号=True |
| `ulist239.f63` | `zhb.full.cash_reserve_wan` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.1619, Spearman=0.7072, LOO稳号=True |
| `ulist239.f63` | `zhb.full.amount` | robust_correlation | 40 | T:20261117, T:20261118 | ulist239, zhb | Pearson=0.9189, Spearman=0.949, LOO稳号=True |
| `ulist239.f63` | `tencent[79]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.4677, Spearman=0.6209, LOO稳号=True |
| `ulist239.f63` | `tencent[76]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.1495, Spearman=0.6592, LOO稳号=True |
| `ulist239.f63` | `tencent[75]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.4719, Spearman=0.7189, LOO稳号=True |
| `ulist239.f63` | `tencent[73]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.1491, Spearman=0.6325, LOO稳号=True |
| `ulist239.f63` | `tencent[72]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.1495, Spearman=0.6592, LOO稳号=True |
| `ulist239.f63` | `tencent[71]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.42, Spearman=0.7411, LOO稳号=True |
| `ulist239.f63` | `tencent[62]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.4548, Spearman=0.6712, LOO稳号=True |
| `ulist239.f63` | `tencent[59]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.2542, Spearman=0.6135, LOO稳号=True |
| `ulist239.f63` | `tencent[58]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.3381, Spearman=0.8946, LOO稳号=True |
| `ulist239.f63` | `tencent[57]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.9189, Spearman=0.949, LOO稳号=True |
| `ulist239.f63` | `tencent[45]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.6127, Spearman=0.7862, LOO稳号=True |
| `ulist239.f63` | `tencent[44]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.6403, Spearman=0.7943, LOO稳号=True |
| `ulist239.f63` | `tencent[37]` | robust_correlation | 40 | T:20261117, T:20261118 | tencent, ulist239 | Pearson=0.9189, Spearman=0.949, LOO稳号=True |
| `ulist239.f63` | `tdx.s_vol` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.2816, Spearman=0.6548, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_raw.s_vol` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.2816, Spearman=0.6548, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_raw.b_vol` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.2682, Spearman=0.678, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_raw.amount` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.9189, Spearman=0.949, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_full.s_vol` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.2816, Spearman=0.6548, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_full.b_vol` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.2682, Spearman=0.678, LOO稳号=True |
| `ulist239.f63` | `tdx.quote_full.amount_wan` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.9189, Spearman=0.949, LOO稳号=True |
| `ulist239.f63` | `tdx.finance_info.zongzichan` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.1533, Spearman=0.6644, LOO稳号=True |
| `ulist239.f63` | `tdx.finance_info.zhuyingshouru` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.3262, Spearman=0.6314, LOO稳号=True |
| `ulist239.f63` | `tdx.finance_info.zhuyinglyrun` | robust_correlation | 40 | T:20261117, T:20261118 | tdx, ulist239 | Pearson=0.1889, Spearman=0.6704, LOO稳号=True |

_仅显示前 100 / 共 500 条。_


## 七、日期与数据质量告警（108）

- 20261017: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261018: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261031: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261101: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261107: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261114: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261121: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261122: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 20261123: 日期目录没有 meta.json 或 raw_*.json，按报告/空目录跳过
- 行情窗口交易日 20261123 无对应采集目录；不会用更早交易日补位，需结合其他采集目录的来源日期检查实际覆盖
- 20261117/tdx_f10: 没有可用记录，快照跳过
- 20261117/tdx_f10_more: 没有可用记录，快照跳过
- 20261118/tdx_f10: 没有可用记录，快照跳过
- 20261118/tdx_f10_more: 没有可用记录，快照跳过
- 20261119/push2: 采集状态 failed
- 20261119/em_kline_f61: 采集状态 partial
- 20261119/em_fund_flow: 采集状态 partial
- 20261119/ulist239: 采集状态 failed
- 20261119/clist: 采集状态 partial
- 20261119/slist: 采集状态 failed
- 20261119/clist: 来源状态为 partial，样本按部分快照参与
- 20261119/clist: 没有可用记录，快照跳过
- 20261119/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261119/em_fund_flow: 没有可用记录，快照跳过
- 20261119/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261119/em_kline_f61: 没有可用记录，快照跳过
- 20261119/push2: 来源状态为 failed，快照跳过
- 20261119/slist: 来源状态为 failed，快照跳过
- 20261119/tdx_f10: 没有可用记录，快照跳过
- 20261119/tdx_f10_more: 没有可用记录，快照跳过
- 20261119/ulist239: 来源状态为 failed，快照跳过
- 20261124/zhb: 采集状态 partial
- 20261124/push2: 采集状态 partial
- 20261124/em_kline_f61: 采集状态 partial
- 20261124/em_fund_flow: 采集状态 partial
- 20261124/ulist239: 采集状态 failed
- 20261124/clist: 采集状态 partial
- 20261124/slist: 采集状态 failed
- 20261124/st_list: 采集状态 partial
- 20261124/clist: 来源状态为 partial，样本按部分快照参与
- 20261124/clist: 没有可用记录，快照跳过
- 20261124/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261124/em_fund_flow: 没有可用记录，快照跳过
- 20261124/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261124/em_kline_f61: 没有可用记录，快照跳过
- 20261124/push2: 来源状态为 partial，样本按部分快照参与
- 20261124/slist: 来源状态为 failed，快照跳过
- 20261124/st_list: 来源状态为 partial，样本按部分快照参与
- 20261124/st_list: 没有可用记录，快照跳过
- 20261124/ulist239: 来源状态为 failed，快照跳过
- 20261124/zhb: 来源状态为 partial，样本按部分快照参与
- 20261125/zhb: 采集状态 partial
- 20261125/push2: 采集状态 failed
- 20261125/em_kline_f61: 采集状态 partial
- 20261125/em_fund_flow: 采集状态 partial
- 20261125/ulist239: 采集状态 failed
- 20261125/clist: 采集状态 partial
- 20261125/slist: 采集状态 failed
- 20261125/st_list: 采集状态 partial
- 20261125/clist: 来源状态为 partial，样本按部分快照参与
- 20261125/clist: 没有可用记录，快照跳过
- 20261125/em_fund_flow: 来源状态为 partial，样本按部分快照参与
- 20261125/em_fund_flow: 没有可用记录，快照跳过
- 20261125/em_kline_f61: 来源状态为 partial，样本按部分快照参与
- 20261125/em_kline_f61: 没有可用记录，快照跳过
- 20261125/push2: 来源状态为 failed，快照跳过
- 20261125/slist: 来源状态为 failed，快照跳过
- 20261125/st_list: 来源状态为 partial，样本按部分快照参与
- 20261125/st_list: 没有可用记录，快照跳过
- 20261125/ulist239: 来源状态为 failed，快照跳过
- 20261125/zhb: 来源状态为 partial，样本按部分快照参与
- 重复快照 kph/20261118: 选择 20261119，忽略 20261118
- 日常碰撞排除来源: ftshare=FTShare private hosted MCP
- 20261117/fuyao/stocks.*.auction_final: 来源原始 collision_eligible=false；按已审计批次日期见证仅开放精确竞价子树，date=20261117，items=20，evidence=research/20261123_fuyao_auction_batch_date_witness.json，响应组装时间戳不作为数据日期
- 20261118/fuyao/stocks.*.auction_final: 来源原始 collision_eligible=false；按已审计批次日期见证仅开放精确竞价子树，date=20261118，items=20，evidence=research/20261123_fuyao_auction_batch_date_witness.json，响应组装时间戳不作为数据日期
- 20261119/fuyao/stocks.*.auction_final: 来源原始 collision_eligible=false；按已审计批次日期见证仅开放精确竞价子树，date=20261119，items=20，evidence=research/20261123_fuyao_auction_batch_date_witness.json，响应组装时间戳不作为数据日期
- 20261124/fuyao/stocks.*.auction_final: 竞价子树已排除；reason=source_data_date_unavailable，data_status='final'，source_data_date=None，source_data_date_basis='not_exposed_by_auction_snapshot_contract'，response_timestamp=1795522449844，response_timestamp_date='2026-11-24'（仅响应组装时间，不作为数据日期），记录数=20
- 20261125/fuyao/stocks.*.auction_final: 竞价子树已排除；reason=source_data_date_unavailable，data_status='final'，source_data_date=None，source_data_date_basis='not_exposed_by_auction_snapshot_contract'，response_timestamp=1795617320262，response_timestamp_date='2026-11-25'（仅响应组装时间，不作为数据日期），记录数=20
- 折叠 36264 条重复字段样本，按快照质量择优；示例: market_sources.code/300860/T:20261117, market_sources.name/300860/T:20261117, market_sources.market/300860/T:20261117, market_sources.time/300860/T:20261117, market_sources.change_pct/300860/T:20261117, market_sources.price/300860/T:20261117, market_sources.change_type/300860/T:20261117, market_sources.date/300860/T:20261117, market_sources.code/300092/T:20261117, market_sources.name/300092/T:20261117
- 20261117/cninfo: 67 条事件记录缺少可解析的自然日，已跳过
- 20261118/cninfo: 67 条事件记录缺少可解析的自然日，已跳过
- 20261119/cninfo: 67 条事件记录缺少可解析的自然日，已跳过
- 20261124/cninfo: 73 条事件记录缺少可解析的自然日，已跳过
- 20261125/cninfo: 74 条事件记录缺少可解析的自然日，已跳过
- 20261117/etf: 772 条 SZ ETF 记录日期值可解析，但缺少已验证的数据日期依据，已跳过
- 20261118/etf: 772 条 SZ ETF 记录日期值可解析，但缺少已验证的数据日期依据，已跳过
- 20261119/etf: 772 条 SZ ETF 记录日期值可解析，但缺少已验证的数据日期依据，已跳过
- 20261117/etf: 924 条市场记录不在所选交易日窗口内，已跳过
- 20261117/market_sources: 32 条市场记录不在所选交易日窗口内，已跳过
- 84 条 verified 源字段来源未确认独立性，作为已知字段跳过重解但不作锚
- 31 条官方契约语义锚可参与对撞；底层来源独立性未确认，强候选标为 L1-C
- 70 条 verified 源字段映射到重复运行时身份；相关运行时路径已退出破解目标，但身份消歧前不作锚
- 61 条 ZHB full-view 路径的所有注册 owner 均已 verified/disproved，但归属不唯一；不作锚，且不作为未知目标重复破解
- 157 条 verified 源字段元数据未达锚点条件（含义冲突 10 条、缺义/占位 156 条、单位冲突 2 条）；已退出破解目标，但保留在元数据补全队列且不作碰撞锚
- 东财-push2(stock/get) 行时间戳日期见证：确认 53 行，日期冲突 0 行，无效时间戳 0 行，跨采集目录字段跳过 0 条
- 东财-ulist239(np/get) 行时间戳日期见证：确认 40 行，日期冲突 0 行，无效时间戳 0 行，跨采集目录字段跳过 0 条
- 开盘啦(kpl_limit_up_detail) 行时间戳日期见证：确认 207 行，日期冲突 0 行，无效时间戳 0 行，跨采集目录字段跳过 0 条
- 东财-ulist239(np/get) 同源行日期见证：确认 40 行，日期冲突 0 行，无效日期 0 行
- 跨源值日期见证 tdx.quote_raw.bid1_vol <- tencent[10]: 76/80 精确，61/64 非零精确，2 个交易日满足日阈值；未达到门槛
- 跨源值日期见证 tdx.quote_raw.ask1_vol <- tencent[20]: 77/80 精确，67/69 非零精确，2 个交易日满足日阈值；未达到门槛
- 另有 8 条告警，详见同名 JSON 报告。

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

策略状态：`ok`；逐源分类字段 79，保守默认未分类字段 1308。L1/L1-C 日期证据：来源日期已确认 0 条，同源行日期见证推断 0 条，跨源值见证推断 0 条，仅语义证据且日期未确认 0 条，其他日期未确认 0 条。

| 同源行日期锚 | 来源 | 行数 | 确认 | 冲突 | 无效锚 | 覆盖字段样本 |
|:--|:--|--:|--:|--:|--:|--:|
| `row_date_witnesses` | `东财-ulist239(np/get)` | 40 | 40 | 0 | 0 | 9600 |
| `row_timestamp_witnesses` | `东财-push2(stock/get)` | 53 | 53 | 0 | 0 | 6042 |
| `row_timestamp_witnesses` | `东财-ulist239(np/get)` | 40 | 40 | 0 | 0 | 9600 |
| `row_timestamp_witnesses` | `开盘啦(kpl_limit_up_detail)` | 207 | 207 | 0 | 0 | 7038 |

| 日期见证关系 | 结果 | 交易日 | 精确样本 | 非零精确样本 | 不同非零值 | 证据 SHA-256 |
|:--|:--|--:|--:|--:|--:|:--|
| `tdx.quote_raw.ask1_vol <- tencent[20]` | thresholds_not_met | 2 | 77/80 | 67/69 | 60 | `9f488224d9a95673bf751451c47a3fd1ae05090b51cf090dc014d66818252d69` |
| `tdx.quote_raw.bid1_vol <- tencent[10]` | thresholds_not_met | 2 | 76/80 | 61/64 | 57 | `9f488224d9a95673bf751451c47a3fd1ae05090b51cf090dc014d66818252d69` |

_本轮 L1/L1-C 没有仅凭静态或缓变字段、且来源日期未确认的关系。_

## 来源字段覆盖与碰撞参与

_窗口字段值样本是经日期筛选、重复折叠和快照择优后载入的非空值；右侧比较次数另受字段类型及来源规则筛选。官方契约字段须有逐字段审定证据，契约语义本身不证明底层数据来源独立。_

| 来源 | 已确认字段 | 契约已确认 | 契约锚 | 独立锚 | L1-C 锚 | 窗口字段 / 字段值样本 / 交易日 |
|:--|--:|--:|--:|--:|--:|--:|
| axdata | 34 | 0 | 0 | 0 | 0 | 34 / 2688 / 5 |
| clist | 29 | 8 | 8 | 29 | 0 | 30 / 13860 / 2 |
| cls | 9 | 2 | 2 | 9 | 0 | 5 / 750 / 0 |
| cninfo | 10 | 4 | 4 | 10 | 0 | 0 / 0 / 0 |
| datacenter | 71 | 24 | 24 | 71 | 0 | 0 / 0 / 0 |
| eltdx | 265 | 191 | 191 | 265 | 0 | 116 / 5564 / 5 |
| em_fund_flow | 15 | 0 | 0 | 15 | 0 | 15 / 600 / 2 |
| em_hot | 39 | 0 | 0 | 39 | 0 | 0 / 0 / 0 |
| em_kline_f61 | 12 | 1 | 1 | 12 | 0 | 2 / 80 / 2 |
| etf | 12 | 7 | 7 | 12 | 0 | 14 / 34840 / 5 |
| event_dc | 88 | 86 | 86 | 88 | 0 | 158 / 149279 / 5 |
| exchange | 12 | 7 | 7 | 12 | 0 | 0 / 0 / 0 |
| ftshare | 6 | 0 | 0 | 0 | 0 | 0 / 0 / 0 |
| ftshare_rest | 32 | 31 | 31 | 0 | 31 | 32 / 3175 / 5 |
| fuyao | 127 | 110 | 110 | 127 | 0 | 35 / 2889 / 5 |
| kph | 14 | 0 | 0 | 14 | 0 | 15 / 3900 / 4 |
| kpl | 20 | 1 | 1 | 20 | 0 | 28 / 7038 / 5 |
| market_sources | 30 | 3 | 0 | 0 | 0 | 49 / 34893 / 5 |
| news_wscn_cctv | 1 | 1 | 0 | 0 | 0 | 2 / 52 / 0 |
| push2 | 73 | 0 | 0 | 73 | 0 | 114 / 6042 / 3 |
| push2ex | 35 | 1 | 1 | 35 | 0 | 16 / 5968 / 5 |
| reports | 46 | 0 | 0 | 46 | 0 | 49 / 98 / 0 |
| research_sina | 3 | 3 | 0 | 0 | 0 | 6 / 732 / 0 |
| sina | 34 | 0 | 0 | 34 | 0 | 39 / 3450 / 5 |
| sina_extended | 6 | 3 | 3 | 6 | 0 | 4 / 400 / 5 |
| slist | 5 | 0 | 0 | 5 | 0 | 1 / 40 / 2 |
| sse_e_interaction | 12 | 7 | 7 | 12 | 0 | 8 / 240 / 0 |
| st_list | 0 | 0 | 0 | 0 | 0 | 6 / 4454 / 3 |
| tdx | 280 | 146 | 146 | 280 | 0 | 138 / 7880 / 5 |
| tencent | 84 | 0 | 0 | 84 | 0 | 88 / 8790 / 5 |
| ulist239 | 82 | 4 | 4 | 82 | 0 | 240 / 9600 / 2 |
| zhb | 246 | 26 | 26 | 246 | 0 | 128 / 13668 / 6 |

| 来源 | 破解目标 | 比较字段 | 作目标比较 | 作右侧比较 | L1-C 锚比较 | L1 / L1-C / L4 关系 | 方法候选涉及 |
|:--|--:|--:|--:|--:|--:|--:|--:|
| axdata | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| clist | 0 | 24 | 0 | 504 | 0 | 0 / 0 / 0 | 0 |
| cls | 0 | 2 | 0 | 32 | 0 | 0 / 0 / 0 | 0 |
| cninfo | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| datacenter | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| eltdx | 0 | 78 | 0 | 332 | 0 | 0 / 0 / 0 | 18 |
| em_fund_flow | 0 | 15 | 0 | 287 | 0 | 0 / 0 / 0 | 0 |
| em_hot | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| em_kline_f61 | 0 | 1 | 0 | 21 | 0 | 0 / 0 / 0 | 0 |
| etf | 1 | 3 | 43 | 50 | 0 | 0 / 0 / 0 | 0 |
| event_dc | 1 | 65 | 449 | 1267 | 0 | 0 / 0 / 0 | 0 |
| exchange | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ftshare | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| ftshare_rest | 0 | 25 | 0 | 595 | 595 | 0 / 0 / 0 | 84 |
| fuyao | 0 | 25 | 0 | 575 | 0 | 0 / 0 / 0 | 47 |
| kph | 0 | 10 | 0 | 216 | 0 | 0 / 0 / 0 | 0 |
| kpl | 1 | 20 | 666 | 559 | 0 | 0 / 0 / 0 | 0 |
| market_sources | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| news_wscn_cctv | 1 | 0 | 45 | 0 | 0 | 0 / 0 / 0 | 0 |
| push2 | 1 | 66 | 18 | 1267 | 0 | 0 / 0 / 1 | 256 |
| push2ex | 0 | 12 | 0 | 252 | 0 | 0 / 0 / 0 | 0 |
| reports | 0 | 9 | 0 | 175 | 0 | 0 / 0 / 0 | 0 |
| research_sina | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| sina | 1 | 32 | 659 | 656 | 0 | 0 / 0 / 0 | 143 |
| sina_extended | 0 | 3 | 0 | 66 | 0 | 0 / 0 / 0 | 5 |
| slist | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| sse_e_interaction | 4 | 2 | 172 | 27 | 0 | 0 / 0 / 0 | 0 |
| st_list | 3 | 0 | 48 | 0 | 0 | 0 / 0 / 0 | 0 |
| tdx | 20 | 104 | 8267 | 444 | 0 | 0 / 0 / 13 | 773 |
| tencent | 0 | 77 | 0 | 1715 | 0 | 0 / 0 / 12 | 250 |
| ulist239 | 2 | 79 | 467 | 1498 | 0 | 0 / 0 / 0 | 82 |
| zhb | 0 | 74 | 0 | 296 | 0 | 0 / 0 / 0 | 22 |

## 来源/接口重叠审阅（不自动停采）

此处按**完整规范路径**和来源实际日期对齐比较已采值，单独呈现同家族、不同仓库或血缘未明来源的重叠。数值一致只说明观测范围内的路径等价候选，不证明底层提供方相同、字段语义相同或整条路由可删除。只有接口字段覆盖、唯一字段、备用关系和复验策略均核实后，才可调整采集路由。
来源对 24 组；保留详情 24 组；路径身份歧义 13 项；采集自动停用：否。

| 来源 A / 仓库 | 来源 B / 仓库 | 血缘关系 | 观测关系 | 共同路径 | 强匹配路径 | 失配路径/失配样本/近似样本/未对齐样本 | A/B 独有路径 | 强匹配完整路径样例 |
|:--|:--|:--|:--|--:|--:|--:|:--|:--|
| `sina` / https://github.com/shidenggui/easyquotation | `tencent` / https://github.com/shidenggui/easyquotation | different_confirmed_provider_families | observed_value_differences | 39 | 1 | 38/3032/653/0 | 0/49 | `[3]` |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | insufficient_aligned_evidence | 16 | 0 | 0/0/0/193 | 12/33 | — |
| `em_fund_flow` / https://github.com/fleetinglife/levistock | `ulist239` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | insufficient_aligned_evidence | 15 | 0 | 0/0/0/600 | 0/225 | — |
| `em_fund_flow` / https://github.com/fleetinglife/levistock | `push2` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | insufficient_aligned_evidence | 15 | 0 | 0/0/0/600 | 0/99 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `push2ex` / https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | insufficient_aligned_evidence | 7 | 0 | 0/0/0/1516 | 42/9 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | provider_relation_unconfirmed | insufficient_aligned_evidence | 4 | 0 | 0/0/0/20 | 45/134 | — |
| `push2ex` / https://github.com/fleetinglife/levistock | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/12 | 13/135 | — |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `push2ex` / https://github.com/fleetinglife/levistock | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/414 | 25/13 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `push2ex` / https://github.com/fleetinglife/levistock | different_confirmed_provider_families | insufficient_aligned_evidence | 3 | 0 | 0/0/0/351 | 12/13 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | insufficient_aligned_evidence | 3 | 0 | 0/0/0/277 | 12/46 | — |
| `ftshare_rest` / — | `tdx` / https://github.com/yanwei99521/easy-tdx, https://github.com/electkismet/eltdx | provider_relation_unconfirmed | insufficient_aligned_evidence | 3 | 0 | 0/0/0/300 | 29/135 | — |
| `ftshare_rest` / — | `push2ex` / https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | insufficient_aligned_evidence | 2 | 0 | 0/0/0/12 | 30/14 | — |
| `push2ex` / https://github.com/fleetinglife/levistock | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | different_confirmed_provider_families | insufficient_aligned_evidence | 1 | 0 | 0/0/0/1 | 15/127 | — |
| `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | provider_relation_unconfirmed | insufficient_aligned_evidence | 1 | 0 | 0/0/0/11 | 48/127 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `sina_extended` / https://github.com/mpquant/Ashare | different_confirmed_provider_families | insufficient_aligned_evidence | 1 | 0 | 0/0/0/2 | 14/3 | — |
| `ftshare_rest` / — | `sina_extended` / https://github.com/mpquant/Ashare | provider_relation_unconfirmed | insufficient_aligned_evidence | 1 | 0 | 0/0/0/100 | 31/3 | — |
| `ftshare_rest` / — | `market_sources` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | insufficient_aligned_evidence | 1 | 0 | 0/0/0/18 | 31/48 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | different_confirmed_provider_families | observed_value_differences | 3 | 0 | 1/3/0/0 | 12/25 | — |
| `ftshare_rest` / — | `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | provider_relation_unconfirmed | observed_value_differences | 2 | 0 | 1/5/0/0 | 30/26 | — |
| `kpl` / https://github.com/LowellLee/kpl, https://github.com/Rainynitesky/kaipanla-data-parser | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | different_confirmed_provider_families | observed_value_differences | 1 | 0 | 1/1/0/0 | 27/127 | — |
| `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | different_confirmed_provider_families | observed_value_differences | 1 | 0 | 1/1/0/0 | 14/127 | — |
| `ftshare_rest` / — | `zhb` / https://github.com/yanwei99521/easy-tdx, https://github.com/yanwei99521/easy-tdx | provider_relation_unconfirmed | observed_value_differences | 1 | 0 | 1/48/0/0 | 31/127 | — |
| `ftshare_rest` / — | `kph` / https://github.com/electkismet/AxData, https://github.com/fleetinglife/levistock | provider_relation_unconfirmed | observed_value_differences | 4 | 0 | 3/6/2/0 | 28/11 | — |
| `push2` / https://github.com/fleetinglife/levistock | `ulist239` / https://github.com/fleetinglife/levistock | same_confirmed_provider_family | observed_value_differences | 113 | 0 | 107/4218/1/80 | 1/127 | — |

强匹配路径不得有值失配、未对齐样本或低信息常量，并达到每条路径至少 5 个信息样本、3 个不同样本日期、3 只证券；宽松舍入窗口只列为独立近似样本数，不计强匹配；该筛选只产生路由复核候选，不取代现有接口专用退出和复验规则。

## AxData 每日接口核验

> 此处汇总采集目录已保存的本地证据，不发起网络请求、不改变注册表状态；AxData 是多源框架，不作为独立字段锚。

### AxData

窗口内有 6 个唯一数据日的轮验记录；重复目录合并 0 条。
静态接口队列：257 个接口，3343 个字段出现项，低于 E3 的字段出现项 3343；当前主动探针白名单 `tencent_realtime_snapshot`。
静态候选策略：static review only until route, parameters, date basis, and request safety are approved。

| 数据日 | 轮验状态 | 探针状态 / 请求数 | 来源身份状态 | 短线配对 | KPH/KPL 配对 | 证据文件 |
|:--|:--|:--|:--|--:|--:|:--|
| 20261117 | already_recorded | sampled / 1 (字段相同/不同 0/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | 34 | full |
| 20261118 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；待核 10 字段；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | 38 | full |
| 20261119 | already_recorded | sampled / 1 (字段相同/不同 0/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | 20 | — | full |
| 20261120 | not_eligible | not_run / 0 (字段相同/不同 0/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing | — | — | meta_summary |
| 20261124 | already_recorded | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: observing；待核 16 字段 | — | — | full |
| 20261125 | sampled | sampled / 1 (字段相同/不同 18/0) | kph_limit_up_history: observing；stock_shortline_indicators_tdx: observing；tencent_realtime_snapshot: partially_redundant（20 个数据日后复验）；待核 1 字段 | 20 | — | full |

被动逐字段比较中的差异计数（跨本窗口唯一数据日累加，不含原始值）：

| 比较路径 | 相同 | 不同 | 缺失/双方空值 |
|:--|--:|--:|--:|
| `axdata_shortline_vs_eltdx:alignment_status` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:beta_60d` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:code` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:full_code` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:instrument_id` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:limit_status` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:market_id` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:opening_rush` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:pe_ttm` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:previous_trade_date` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:symbol` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:target_trade_date` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:tdx_code` | 0 | 80 | 0 |
| `axdata_shortline_vs_eltdx:open_amount` | 12 | 68 | 0 |
| `axdata_shortline_vs_eltdx:open_volume_hand` | 12 | 68 | 0 |
| `axdata_shortline_vs_eltdx:open_volume_ratio` | 12 | 68 | 0 |
| `axdata_shortline_vs_eltdx:open_prev_amount_ratio` | 16 | 64 | 0 |
| `axdata_shortline_vs_eltdx:auction_prev_volume_ratio` | 18 | 59 | 3 |
| `axdata_shortline_vs_eltdx:open_turnover_z` | 34 | 46 | 0 |
| `axdata_shortline_vs_eltdx:open_prev_seal_ratio` | 3 | 5 | 72 |
| `axdata_shortline_vs_eltdx:ladder_level` | 0 | 4 | 76 |
| `axdata_shortline_vs_eltdx:limit_board_text` | 3 | 4 | 73 |
| `axdata_shortline_vs_eltdx:seal_amount` | 76 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_to_amount_ratio` | 76 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_to_float_ratio` | 76 | 4 | 0 |
| `axdata_shortline_vs_eltdx:seal_prev_ratio` | 7 | 1 | 72 |

## 字母字段名语义提示（仅候选）

窗口内观察到 108 条需审阅的字母字段路径：含词义线索 18 条，仅拆词 90 条。
完整逐条记录保存在碰撞 JSON；名称线索清单：`docs/field_verification/20261014/20261014_alphabetic_field_name_inventory.csv`。
> 拼音、英文、缩写和混合拆词只用于检索候选；必须结合原始值、接口定义和独立来源复核，不得据此定案或改写主字典。

| 逐源字段路径 | 状态/审阅范围 | 名称形式与拆词 | 词义线索（非释义） | 样本日期 |
|:--|:--|:--|:--|:--|
| `市场源(market_sources)::market` | verified / verified_metadata_gap | recognized_english_word_candidate: market | 市场 | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-push2ex::code` | verified / verified_metadata_gap | recognized_english_word_candidate: code | 代码 | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-push2ex::name` | verified / verified_metadata_gap | recognized_english_word_candidate: name | 名称 | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::limit_count` | verified / verified_metadata_gap | snake_case_or_mixed: limit count | 涨跌停限制 + 数量/次数 | T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::plate_limit_up_count` | verified / verified_metadata_gap | snake_case_or_mixed: plate limit up count | 涨跌停限制 + 上/涨 + 数量/次数 | T:20261118, T:20261124, T:20261125 |
| `TDX(双命名源)::cunhuo` | verified / verified_metadata_gap | recognized_pinyin_phrase_candidate: cunhuo | 存货 | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX(双命名源)::liudongfuzhai` | verified / verified_metadata_gap | recognized_pinyin_phrase_candidate: liudongfuzhai | 流动负债 | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX(双命名源)::zibengongjijin` | verified / verified_metadata_gap | recognized_pinyin_phrase_candidate: zibengongjijin | 资本公积金 | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX(双命名源)::zongzichan` | verified / verified_metadata_gap | recognized_pinyin_phrase_candidate: zongzichan | 总资产 | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `同花顺-fuyao::snapshot.open_price` | verified / verified_metadata_gap | snake_case_or_mixed: snapshot open price | 开盘 + 价格 | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX(双命名源)::pre_close` | verified / verified_metadata_gap | snake_case_or_mixed: pre close | 前/预 + 收盘 | T:20261124 |
| `reports::count` | verified / verified_metadata_gap | recognized_english_word_candidate: count | 数量/次数 | C:20261119, C:20261123 |
| `reports::lastEmRatingCode` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Code | 最近/上一期 + 代码 | C:20261119, C:20261123 |
| `reports::lastEmRatingName` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Name | 最近/上一期 + 名称 | C:20261119, C:20261123 |
| `reports::lastEmRatingValue` | verified / verified_metadata_gap | camel_case_or_mixed: last Em Rating Value | 最近/上一期 + 值 | C:20261119, C:20261123 |
| `reports::market` | verified / verified_metadata_gap | recognized_english_word_candidate: market | 市场 | C:20261119, C:20261123 |
| `reports::predictLastYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict Last Year Eps | 最近/上一期 + 每股收益 | C:20261119, C:20261123 |
| `reports::predictLastYearPe` | verified / verified_metadata_gap | camel_case_or_mixed: predict Last Year Pe | 最近/上一期 + 市盈率 | C:20261119, C:20261123 |
| `东财-event_dc(可转债列表)::convertible_bonds[].IS_CONVERT_STOCK` | verified / verified_metadata_gap | runtime_tokenization_only: IS CONVERT STOCK | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(可转债列表)::convertible_bonds[].RATING` | verified / verified_metadata_gap | runtime_tokenization_only: RATING | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(可转债列表)::convertible_bonds[].PBV_RATIO` | verified / verified_metadata_gap | runtime_tokenization_only: PBV RATIO | — | T:20261119, T:20261124, T:20261125 |
| `开盘啦(kpl_limit_up_detail)::raw_columns.col_19` | verified / verified_metadata_gap | runtime_tokenization_only: col 19 | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `开盘啦(kpl_limit_up_detail)::seal_amount` | verified / verified_metadata_gap | snake_case_or_mixed: seal amount | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `开盘啦(kpl_limit_up_detail)::seal_amount` | verified / verified_metadata_gap | snake_case_or_mixed: seal amount | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `财联社(cls)::content` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: content | — | C:20261119, C:20261124, C:20261125 |
| `财联社(cls)::reading_num` | verified / verified_metadata_gap | snake_case_or_mixed: reading num | — | C:20261119, C:20261124, C:20261125 |
| `财联社(cls)::title` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: title | — | C:20261119, C:20261124, C:20261125 |
| `市场源(market_sources)::one_word` | unverified / unverified_semantics | snake_case_or_mixed: one word | — | T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::plate_amount` | verified / verified_metadata_gap | snake_case_or_mixed: plate amount | — | T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::plate_code` | verified / verified_metadata_gap | snake_case_or_mixed: plate code | — | T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::plate_name` | verified / verified_metadata_gap | snake_case_or_mixed: plate name | — | T:20261118, T:20261124, T:20261125 |
| `市场源(market_sources)::popular` | unverified / unverified_semantics | unsegmented_latin_pinyin_or_word: popular | — | T:20261118, T:20261124, T:20261125 |
| `ZHB-tdxstat::stat.unknown_2` | verified / verified_metadata_gap | snake_case_or_mixed: stat unknown 2 | — | T:20261117, T:20261118, T:20261119, T:20261120, T:20261123, T:20261124 |
| `ZHB-tdxstat::stat.unknown_26` | verified / verified_metadata_gap | snake_case_or_mixed: stat unknown 26 | — | T:20261117, T:20261118, T:20261119, T:20261120, T:20261123, T:20261124 |
| `FTShare REST::amplitude` | verified / verified_metadata_gap | runtime_tokenization_only: amplitude | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::avg` | verified / verified_metadata_gap | runtime_tokenization_only: avg | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::bid_ask_ratio` | verified / verified_metadata_gap | runtime_tokenization_only: bid ask ratio | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::board` | verified / verified_metadata_gap | runtime_tokenization_only: board | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::listing_date` | verified / verified_metadata_gap | runtime_tokenization_only: listing date | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::name` | verified / verified_metadata_gap | runtime_tokenization_only: name | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::st` | verified / verified_metadata_gap | runtime_tokenization_only: st | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::status` | verified / verified_metadata_gap | runtime_tokenization_only: status | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::symbol` | verified / verified_metadata_gap | runtime_tokenization_only: symbol | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::symbol_id` | verified / verified_metadata_gap | runtime_tokenization_only: symbol id | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::turnover_rate` | verified / verified_metadata_gap | runtime_tokenization_only: turnover rate | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].CLOSE_PRICE` | verified / verified_metadata_gap | runtime_tokenization_only: CLOSE PRICE | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].ISSUE_WAY_EXPLAIN` | verified / verified_metadata_gap | runtime_tokenization_only: ISSUE WAY EXPLAIN | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].IS_REGISTRATION` | verified / verified_metadata_gap | runtime_tokenization_only: IS REGISTRATION | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].LATELY_PRICE` | verified / verified_metadata_gap | runtime_tokenization_only: LATELY PRICE | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].MAIN_BUSINESS` | verified / verified_metadata_gap | runtime_tokenization_only: MAIN BUSINESS | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `同花顺-fuyao::snapshot.prev_price` | verified / verified_metadata_gap | snake_case_or_mixed: snapshot prev price | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::big_order_300w_net` | unverified / unverified_semantics | runtime_tokenization_only: big order 300 w net | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::institution_add` | unverified / unverified_semantics | runtime_tokenization_only: institution add | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::main_inflow` | unverified / unverified_semantics | snake_case_or_mixed: main inflow | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::pe_next` | unverified / unverified_semantics | runtime_tokenization_only: pe next | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::pe_now` | unverified / unverified_semantics | runtime_tokenization_only: pe now | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::strength` | verified / verified_metadata_gap | runtime_tokenization_only: strength | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `市场源(market_sources)::total_value` | unverified / unverified_semantics | runtime_tokenization_only: total value | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `FTShare REST::pe_ttm` | verified / verified_metadata_gap | runtime_tokenization_only: pe ttm | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `东财-event_dc(IPO发行记录)::ipo_calendar[].INFO_CODE` | verified / verified_metadata_gap | runtime_tokenization_only: INFO CODE | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `同花顺-fuyao::auction_final.auction_volume_ratio` | verified / verified_metadata_gap | runtime_tokenization_only: auction volume ratio | — | T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.float_market_cap` | verified / verified_metadata_gap | runtime_tokenization_only: float market cap | — | T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.last_price` | verified / verified_metadata_gap | runtime_tokenization_only: last price | — | T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.open_price` | verified / verified_metadata_gap | runtime_tokenization_only: open price | — | T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.pre_close_price` | verified / verified_metadata_gap | runtime_tokenization_only: pre close price | — | T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_volume` | verified / verified_metadata_gap | runtime_tokenization_only: auction volume | — | T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_amount` | verified / verified_metadata_gap | runtime_tokenization_only: auction amount | — | T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_price` | verified / verified_metadata_gap | runtime_tokenization_only: auction price | — | T:20261117, T:20261118, T:20261119 |
| `同花顺-fuyao::auction_final.auction_unmatched` | verified / verified_metadata_gap | runtime_tokenization_only: auction unmatched | — | T:20261117, T:20261118, T:20261119 |
| `市场源(market_sources)::rank` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: rank | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX(双命名源)::industry` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: industry | — | T:20261124 |
| `TDX(双命名源)::province` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: province | — | T:20261124 |
| `TDX-eltdx(适配层)::adjust_mode` | verified / verified_metadata_gap | snake_case_or_mixed: adjust mode | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::anchor_date_raw` | verified / verified_metadata_gap | snake_case_or_mixed: anchor date raw | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::category` | unverified / unverified_semantics | unsegmented_latin_pinyin_or_word: category | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::period_name` | verified / verified_metadata_gap | snake_case_or_mixed: period name | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::raw_payload` | unverified / unverified_semantics | snake_case_or_mixed: raw payload | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `TDX-eltdx(适配层)::sort_by` | unverified / unverified_semantics | snake_case_or_mixed: sort by | — | T:20261117, T:20261118, T:20261119, T:20261124, T:20261125 |
| `reports::attachType` | verified / verified_metadata_gap | camel_case_or_mixed: attach Type | — | C:20261119, C:20261123 |
| `reports::column` | verified / verified_metadata_gap | unsegmented_latin_pinyin_or_word: column | — | C:20261119, C:20261123 |
| `reports::emIndustryCode` | unverified / unverified_semantics | camel_case_or_mixed: em Industry Code | — | C:20261119, C:20261123 |
| `reports::emRatingCode` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Code | — | C:20261119, C:20261123 |
| `reports::emRatingName` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Name | — | C:20261119, C:20261123 |
| `reports::emRatingValue` | verified / verified_metadata_gap | camel_case_or_mixed: em Rating Value | — | C:20261119, C:20261123 |
| `reports::encodeUrl` | conflict / unverified_semantics | camel_case_or_mixed: encode Url | — | C:20261119, C:20261123 |
| `reports::industryCode` | verified / verified_metadata_gap | camel_case_or_mixed: industry Code | — | C:20261119, C:20261123 |
| `reports::industryName` | verified / verified_metadata_gap | camel_case_or_mixed: industry Name | — | C:20261119, C:20261123 |
| `reports::indvInduCode` | verified / verified_metadata_gap | camel_case_or_mixed: indv Indu Code | — | C:20261119, C:20261123 |
| `reports::indvInduName` | verified / verified_metadata_gap | camel_case_or_mixed: indv Indu Name | — | C:20261119, C:20261123 |
| `reports::indvIsNew` | verified / verified_metadata_gap | camel_case_or_mixed: indv Is New | — | C:20261119, C:20261123 |
| `reports::infoCode` | verified / verified_metadata_gap | camel_case_or_mixed: info Code | — | C:20261119, C:20261123 |
| `reports::newPurchaseDate` | verified / verified_metadata_gap | camel_case_or_mixed: new Purchase Date | — | C:20261119, C:20261123 |
| `reports::orgCode` | verified / verified_metadata_gap | camel_case_or_mixed: org Code | — | C:20261119, C:20261123 |
| `reports::orgName` | verified / verified_metadata_gap | camel_case_or_mixed: org Name | — | C:20261119, C:20261123 |
| `reports::orgSName` | verified / verified_metadata_gap | camel_case_or_mixed: org S Name | — | C:20261119, C:20261123 |
| `reports::orgType` | unverified / unverified_semantics | camel_case_or_mixed: org Type | — | C:20261119, C:20261123 |
| `reports::predictNextTwoYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict Next Two Year Eps | — | C:20261119, C:20261123 |
| `reports::predictNextYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict Next Year Eps | — | C:20261119, C:20261123 |
| `reports::predictThisYearEps` | verified / verified_metadata_gap | camel_case_or_mixed: predict This Year Eps | — | C:20261119, C:20261123 |
| `reports::publishDate` | verified / verified_metadata_gap | camel_case_or_mixed: publish Date | — | C:20261119, C:20261123 |

Markdown 显示前 100 条；其余 8 条完整保留在 JSON。

## 探索候选持续跟踪

研究台账：`collision_research_state.json.gz`；累计历史跟踪候选对 4709，本报告候选对 507，历史复现 71，新发现 0。
台账保留报告引用、证据交易日、来源和碰撞指标；仅供后续研究回看，不会自动改变字段状态、碰撞锚或主字典。新报告只将 `actionable_L1`、L4 和主动方法候选写入待研究队列；已登记关系的复验单独展示，历史跟踪记录不会被删除。

## 候选覆盖、公式与下一步采样

本节用于定位证据缺口和安排后续取样。相关性、公式与样本优先级均为探索候选；不会改变 L1/L1-U 门槛、来源独立性或主字典。

- 未知目标 35 个；其中有方法候选 19 个、无候选 16 个；多候选目标 18 个；有官方契约锚强匹配 0 个、诊断命中 0 个，日期值候选 0 个。
- 方法候选生成 840 条；全局详细项保留 500/500，另按目标字段保留 5 条；完整明细 840 条在 JSON `method_candidate_inventory`；未归档明细 0 条。
- 字段覆盖详情：available；覆盖身份 1660，读取 6 份本地索引。

### 优先处理字段

| 未知字段 | 核验入口 | 当前诊断 | 官方锚强/诊断 | 独立对比/候选数 | 独立锚家族/本源日期 | 建议复核股票 | 最强候选线索 |
|:--|:--|:--|--:|--:|:--|:--|:--|
| `tdx.quote_raw.open_amount` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 90 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | ftshare_rest.open (robust_correlation,semantic_label); push2.f48 (robust_correlation,affine_formula) |
| `tdx.quote_raw.unknown_3` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 90 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | push2.f48 (robust_correlation,affine_formula); push2.f142 (robust_correlation,affine_formula) |
| `ulist239.f63` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 426 / 82 | 8 家族 / 426 对 / 本源 2 日 | 601288 (31.310773) | zhb.tipinfo.hg_amount_yi (robust_correlation,affine_formula); zhb.stat2.change_30k_bar_ref (robust_correlation) |
| `tdx.quote_raw.bid_vol3` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 76 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[16] (robust_correlation,affine_formula); tencent[14] (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol2` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 67 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[26] (robust_correlation,affine_formula); tencent[22] (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol5` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 61 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[28] (robust_correlation,affine_formula); sina[28] (robust_correlation,affine_formula) |
| `tdx.quote_raw.active1` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 50 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[76] (robust_correlation); tencent[75] (robust_correlation) |
| `tdx.quote_raw.active2` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 50 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[76] (robust_correlation); tencent[75] (robust_correlation) |
| `tdx.quote_raw.bid_vol2` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 40 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[12] (robust_correlation,affine_formula); sina[12] (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol3` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 36 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[26] (robust_correlation,affine_formula); tencent[24] (robust_correlation,affine_formula) |
| `tdx.quote_raw.bid_vol4` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 31 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[16] (robust_correlation,affine_formula); tencent[14] (robust_correlation,affine_formula) |
| `tdx.quote_raw.cur_vol` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 30 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | sina[8] (robust_correlation,affine_formula); fuyao.snapshot.volume (robust_correlation,affine_formula) |
| `tdx.quote_raw.vol` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 28 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | sina[8] (robust_correlation,affine_formula); fuyao.snapshot.volume (robust_correlation,affine_formula) |
| `tdx.quote_full.rise_speed` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 27 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[80] (robust_correlation); tencent[47] (robust_correlation) |
| `tdx.quote_raw.bid_vol1` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 25 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[10] (robust_correlation,affine_formula); sina[10] (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol1` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 21 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[24] (robust_correlation,affine_formula); tencent[20] (robust_correlation,affine_formula) |
| `tdx.quote_raw.ask_vol4` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 18 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[26] (robust_correlation,affine_formula); tencent[24] (robust_correlation,affine_formula) |
| `tdx.quote_raw.bid_vol5` | 检查官方锚对撞 | 存在多个候选，需区分 | 0/0 | 410 / 17 | 8 家族 / 410 对 / 本源 0 日 | no_shared_stock_holdout | tencent[18] (robust_correlation,affine_formula); sina[18] (robust_correlation,affine_formula) |
| `tdx.quote_raw.trading_status` | 检查官方锚对撞 | 单候选，需外部证据 | 0/0 | 410 / 1 | 8 家族 / 410 对 / 本源 0 日 | — | push2.f121 (robust_correlation) |
| `st_list.pct_change` | 检查官方锚对撞 | 来源血缘缺口 | 0/0 | 0 / 0 | 0 家族 / 0 对 / 本源 0 日 | — | — |
| `st_list.price` | 检查官方锚对撞 | 来源血缘缺口 | 0/0 | 0 / 0 | 0 家族 / 0 对 / 本源 0 日 | — | — |
| `st_list.st_type` | 检查官方锚对撞 | 来源血缘缺口 | 0/0 | 0 / 0 | 0 家族 / 0 对 / 本源 0 日 | — | — |
| `etf.etf_sz.fund_category` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 41 / 0 | 7 家族 / 41 对 / 本源 0 日 | — | — |
| `event_dc.ipo_calendar[].PE_TTM` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 426 / 0 | 8 家族 / 426 对 / 本源 0 日 | — | — |
| `kpl.raw_columns.col_02` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 643 / 0 | 8 家族 / 643 对 / 本源 0 日 | — | — |
| `news_wscn_cctv.title` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 43 / 0 | 8 家族 / 43 对 / 本源 0 日 | — | — |
| `sina[36]` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 636 / 0 | 8 家族 / 636 对 / 本源 0 日 | — | — |
| `sse_e_interaction.answer` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 41 / 0 | 7 家族 / 41 对 / 本源 0 日 | — | — |
| `sse_e_interaction.asker` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 41 / 0 | 7 家族 / 41 对 / 本源 0 日 | — | — |
| `sse_e_interaction.question` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 41 / 0 | 7 家族 / 41 对 / 本源 0 日 | — | — |
| `sse_e_interaction.question_time` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 41 / 0 | 7 家族 / 41 对 / 本源 0 日 | — | — |
| `tdx.quote_raw.server_time` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 38 / 0 | 7 家族 / 38 对 / 本源 0 日 | — | — |
| `tdx.quote_raw.unknown_2` | 检查官方锚对撞 | 覆盖字段未映射到运行路径 | 0/0 | 410 / 0 | 8 家族 / 410 对 / 本源 0 日 | — | — |
| `push2.f131` | 检查官方锚对撞 | 共同样本不足 | 0/0 | 16 / 0 | 7 家族 / 16 对 / 本源 3 日 | — | — |
| `ulist239.f145` | 检查官方锚对撞 | 共同样本不足 | 0/0 | 16 / 0 | 7 家族 / 16 对 / 本源 2 日 | — | — |

### 舍入近似数值线索（仅研究，不算 L1/L1-U；0 组）

近似窗口只用于提示复核：需核对双方原始单位、展示精度和来源口径；不得把该命中率当作字段语义结论或注册表写回依据。完整明细在 JSON `candidate_triage.approximate_matches`。

_本轮没有达到近似筛查门槛的关系。_


### 补足全局截断的字段候选（5）

| 未知字段 | 候选字段 | 方法 | 样本 | 日期 | 来源 |
|:--|:--|:--|--:|:--|:--|
| `tdx.quote_full.rise_speed` | `tencent[80]` | robust_correlation | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.active1` | `tencent[76]` | robust_correlation | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.active2` | `tencent[76]` | robust_correlation | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.ask_vol1` | `tencent[86]` | affine_formula | 20 | T:20261124 | tdx, tencent |
| `tdx.quote_raw.trading_status` | `push2.f121` | robust_correlation | 13 | T:20261124 | push2, tdx |

### 双输入公式候选
本轮未发现通过留出筛选的公式候选；测试组合 0 个。


### 已知映射与已证伪关系的候选校准

- 已登记正向对照：当前窗口有 167 组独立数值关系可评估，157 组被方法候选识别；样本不足 10 组。此计数仅检查方法覆盖，不是准确率。
- 已证伪负向对照：数值关系 0 组，其中仍有方法信号 0 组；这些信号被隔离，不进入普通候选。

### 采集覆盖异常源

- baidu: 20261119, 20261124, 20261125 ({'pending_validation': 5})
- clist: 20261119, 20261124, 20261125 ({'ok': 2, 'partial': 3})
- em_fund_flow: 20261119, 20261124, 20261125 ({'ok': 2, 'partial': 3})
- em_hot: 20261119, 20261124, 20261125 ({'context_only': 5})
- em_kline_f61: 20261119, 20261124, 20261125 ({'ok': 2, 'partial': 3})
- exchange: 20261119, 20261124, 20261125 ({'context_only': 5})
- ftshare: 20261119, 20261124, 20261125 ({'deprecated': 5})
- push2: 20261119, 20261124, 20261125 ({'failed': 2, 'ok': 2, 'partial': 1})
- slist: 20261119, 20261124, 20261125 ({'failed': 3, 'ok': 2})
- st_list: 20261124, 20261125 ({'ok': 3, 'partial': 2})
- ulist239: 20261119, 20261124, 20261125 ({'failed': 3, 'ok': 2})
- zhb: 20261124, 20261125 ({'ok': 4, 'partial': 2})

## 低信息与日期语义专项队列

恒空、恒零或当前恒定字段不参与普通碰撞；状态表示当前样本没有区分力，新采样出现有效变化后重新纳入。日期形状只代表值可解析为日期，必须查清业务角色，不能拿字段值代替来源 `as_of_date`。
低信息未知路径 130 项，状态分布 `{'all_missing_or_blank': 5, 'constant_zero': 32, 'constant_value': 93}`。

### 等待新信息的字段

| 完整字段路径 | 状态 | 观测/非空/缺失或空白/不同值 | 样本日期数 | 示例值 |
|:--|:--|--:|--:|:--|
| `reports.emIndustryCode` | all_missing_or_blank | 2/0/2/0 | 2 | `` |
| `eltdx.limit_ladder.market_id` | constant_zero | 5/5/0/1 | 4 | `0` |
| `eltdx.raw_payload` | all_missing_or_blank | 5/0/5/0 | 5 | `` |
| `sina[34]` | constant_zero | 10/10/0/1 | 5 | `0.0000` |
| `sina[35]` | constant_zero | 10/10/0/1 | 5 | `0` |
| `tdx.quote_raw.unknown_5` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_6` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_7` | constant_zero | 20/20/0/1 | 1 | `0` |
| `tdx.quote_raw.unknown_8` | constant_zero | 20/20/0/1 | 1 | `0` |
| `ulist239.f120` | constant_zero | 40/40/0/1 | 2 | `0` |
| `ulist239.f125` | constant_zero | 40/40/0/1 | 2 | `0` |
| `ulist239.f126` | constant_zero | 40/40/0/1 | 2 | `0` |
| `ulist239.f137` | constant_zero | 40/40/0/1 | 2 | `0.0` |
| `ulist239.f138` | constant_zero | 40/40/0/1 | 2 | `0.0` |
| `ulist239.f194` | constant_zero | 40/40/0/1 | 2 | `0` |
| `ulist239.f216` | constant_zero | 40/40/0/1 | 2 | `0` |
| `ulist239.f223` | constant_zero | 40/40/0/1 | 2 | `0` |
| `push2.f123` | constant_zero | 53/53/0/1 | 3 | `0.0` |
| `push2.f124` | constant_zero | 53/53/0/1 | 3 | `0.0` |
| `push2.f125` | constant_zero | 53/53/0/1 | 3 | `0.0` |
| `push2.f134` | constant_zero | 53/53/0/1 | 3 | `0` |
| `event_dc.ipo_calendar[].CURRENT_ONEWORD_NUM` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].IS_1YEAR` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].IS_1YEAR_APPLY` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].IS_BALLOT_NUM` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].IS_BEIJING` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].IS_CALENDAR_DATA` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].IS_PROFIT` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].IS_REGISTRATION_NEW` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].IS_UNOPEN` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].OPEN_CHANGERATE` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].PREDICT_ISSUE_PRICE` | constant_zero | 100/100/0/1 | 5 | `0` |
| `event_dc.ipo_calendar[].PREDICT_ISSUE_PRICE2` | constant_zero | 100/100/0/1 | 5 | `0` |
| `tencent[29]` | all_missing_or_blank | 100/0/100/0 | 5 | `` |
| `tencent[55]` | all_missing_or_blank | 100/0/100/0 | 5 | `` |
| `kpl.raw_columns.col_03` | all_missing_or_blank | 207/0/207/0 | 5 | `` |
| `kph.open_time` | constant_zero | 260/260/0/1 | 4 | `0` |
| `reports.orgType` | constant_value | 2/2/0/1 | 2 | `white` |
| `eltdx.category` | constant_value | 5/5/0/1 | 5 | `沪深A股` |
| `eltdx.limit_ladder.limit_status` | constant_value | 5/5/0/1 | 4 | `sealed` |
| `eltdx.sort_by` | constant_value | 5/5/0/1 | 5 | `涨幅` |
| `sina[37]` | constant_value | 10/10/0/1 | 5 | `B` |
| `sina[38]` | constant_value | 10/10/0/1 | 5 | `T` |
| `tdx.quote_raw.decimal_point` | constant_value | 20/20/0/1 | 1 | `2` |
| `ulist239.f104` | constant_value | 40/40/0/1 | 2 | `-` |
| `ulist239.f105` | constant_value | 40/40/0/1 | 2 | `-` |
| `ulist239.f106` | constant_value | 40/40/0/1 | 2 | `-` |
| `ulist239.f107` | constant_value | 40/40/0/1 | 2 | `5` |
| `ulist239.f108` | constant_value | 40/40/0/1 | 2 | `-` |
| `ulist239.f116` | constant_value | 40/40/0/1 | 2 | `-` |

_显示前 50 / 共 130 项；完整清单在 JSON。_

日期值候选 0 项；应先查官方定义和完整路径，再确定上市日、记录更新日、报告期、公告/事件日、生效日或来源数据日。

_本窗口没有达到日期值形状筛查门槛的未知字段。_

## 候选身份与人工审阅状态

- 候选身份：生成 853 条，唯一候选 853 个，重复身份 0，无效身份 0。
- 审阅台账：可用；当前状态 `pending`；已审 0，待处理 853，覆盖率 0.0%。
- 重复归并组：0；每个成员均保留到代表候选的反向追溯。
- 处置计数：`accepted_for_adjudication` 0；`duplicate_grouped` 0；`insufficient_evidence` 0；`needs_external_evidence` 0；`rejected` 0；`unreviewed` 853。
- `accepted_for_adjudication` 只表示可进入现有证据裁决流程；审阅台账不会修改主字典或字段注册表。

## 报告完整性与审阅范围

- 机器可读完整性：`complete`；方法候选生成 840 条，完整明细保存 840 条，缺失 0 条，多余 0 条，重复 0 条，身份无效 0 条。
- 全量方法候选位于同名 JSON 的 `method_candidate_inventory`；Markdown 的 Top-N 表格是导航摘要，不能代替全量 JSON 审阅。
- 候选审阅数据对账：`complete`；唯一候选 853 个，审阅 0 个，待处理 853 个；人工审阅进度与机器清单完整性分别统计。
- Markdown 未逐行展示、但 JSON 保留的部分：
  - `method_candidates`：展示 100 / 500，摘要省略 400 条。
  - `method_candidate_inventory`：展示 0 / 840，摘要省略 840 条。
  - `candidate_triage.low_information_fields`：展示 50 / 130，摘要省略 80 条。
  - `diagnostics`：展示 100 / 108，摘要省略 8 条。
- 完整性对账通过；逐目标复核仍须覆盖 JSON 的全部明细，并为每项记录已检查、重复归并、证据不足或需外部核验的处置。
