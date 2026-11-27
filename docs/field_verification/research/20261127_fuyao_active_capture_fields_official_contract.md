# Fuyao active-capture fields: official contract notes

Review date: 2026-11-27. The provider's live, unversioned [complete API contract](https://fuyao.aicubes.cn/llms-full.txt) was checked directly on this date. The notes below paraphrase the relevant response-field tables; the online document remains the authority.

## Contract definitions

| Field | Official contract meaning | Contract locator |
| --- | --- | --- |
| `name` | A-share security display name; the stock-pool and auction pages call it the short name/name. | Limit-up, limit-down and limit-break pool `data.item[]`; auction snapshot and short-term benchmark `item[]`; valuation snapshot `data.item[]`. |
| `stock_name` | Stock name attached to an anomaly-analysis record. | `GET /api/a-share/special-data/anomaly-analysis-list`, `data.item[]`. |
| `thscode` | Full standard A-share code including the exchange suffix, such as `600519.SH`. | Financial-statement common response fields; anomaly, limit-pool, auction and valuation records. |
| `ticker` | Six-digit stock code without the exchange suffix. | Financial-statement common response fields; limit-pool, auction and valuation records. |
| `currency` | Financial-statement currency code; A-share statements use `CNY`. | Common response fields for A-share financial statements. |
| `period` | `annual` or `quarterly` query-period selector echoed in each financial-statement row; it does not identify a row's fiscal period end. | Financial-statement request parameters and common response fields. |
| `total` | Total matching rows in the pool pagination metadata. | Limit-pool `data.pagination.total`. |
| `item` | Array of business records returned by the endpoint. | Limit-pool `data.item`. |

## Project paths and limits

- `stock_common/sc_fuyao.py` maps the active routes to the provider endpoints. The adapter returns pool `data` with its `pagination` and `item` members intact; anomaly retrieval extracts `data.item`.
- `scripts/capture_verified_collectors.py` preserves pool `item`, copies `pagination.total` to the project output, and computes `count_captured = len(item)`. It writes anomaly records to `market.anomaly_list`.
- The retained raw-path counts and each raw/meta pair's canonical LF SHA-256 are in [`20261127_fuyao_active_capture_field_audit.csv`](20261127_fuyao_active_capture_field_audit.csv). Exact normalized output paths and aggregate observed types/counts are in [`20261127_fuyao_active_capture_field_paths.csv`](20261127_fuyao_active_capture_field_paths.csv); the corresponding manifest and checks are in [`20261127_fuyao_active_capture_field_audit.json`](20261127_fuyao_active_capture_field_audit.json).
- These are identity, contract and output-provenance conclusions. The special-data units have no confirmed `source_as_of_date`; `date_ms` records the requested pool day, and the auction response timestamp is assembly time. The evidence does not establish source freshness, independent network fetches, cross-source equivalence or event/fiscal dates.
- The pool API contract specifies a full `thscode` per record, but one retained down-pool row (`20261026`, ticker `002731`, name `萃华退`) contains an empty `thscode`. Its raw value is kept unchanged and no exchange suffix is inferred.
