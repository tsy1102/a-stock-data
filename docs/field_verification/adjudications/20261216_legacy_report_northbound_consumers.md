# 旧报告北向持仓消费记录

五个旧报告脚本于本次退役。以下记录保留 2026-11-16 北向持仓裁决引用的历史消费位置。字段来源判断仍以[原裁决](20261116_eastmoney_northbound_semantics.md)、原始样本和适配器为准。

退役前的代码可从 Git 提交 `694655082448dd50eef9bfe9657d6371934d01a7` 查询。

| 历史文件 | Git blob |
| --- | --- |
| `get_sht_report.py` | `73e1cee0d2456209a997e07aa0a5898fcbbcf96c` |
| `get_med_report.py` | `551705b38c26700b6a69d4e5f9014dc7de795e99` |

两处报告读取 `get_northbound_hold_async` 的结果，并将缺失的变动股数显示为“—”。报告消费不能证明上游返回了 `CHANGE_SHARES`。

```python
_change_shares = d.get('change_shares')
_change_shares_text = (
    f"{float(_change_shares) / 1e4:+12.0f}"
    if _change_shares is not None
    else f"{'—':>12}"
)
```
