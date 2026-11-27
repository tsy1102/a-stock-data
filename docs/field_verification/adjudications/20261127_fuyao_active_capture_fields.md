# Fuyao active-capture field contract and output-path adjudication

Reviewed: 2026-11-27. This round uses retained evidence from the configured capture floor `2026-10-15` onward; no capture was run for this review. No raw sample, ZHB archive or parsed cache before the floor was read.

## Decisions

The machine-readable source-contract decisions are in [`20261127_fuyao_active_capture_fields.json`](20261127_fuyao_active_capture_fields.json). They verify these eight source fields against the current official Fuyao contract:

| Identity | Decision |
| --- | --- |
| `同花顺-fuyao::name` | A-share security display name (the official endpoint tables call it stock short name/name). |
| `同花顺-fuyao::stock_name` | Stock name attached to an anomaly-analysis record. |
| `同花顺-fuyao::thscode` | Full standard A-share code with exchange suffix. |
| `同花顺-fuyao::ticker` | Six-digit stock code without exchange suffix. |
| `同花顺-fuyao::currency` | Financial-statement currency code; A-share records use `CNY`. |
| `同花顺-fuyao::period` | `annual` / `quarterly` request-period selector echoed in financial rows; not the fiscal period end. |
| `同花顺-fuyao::total` | Pool pagination's total matching record count, mapped from `data.pagination.total`; unit `条`. |
| `同花顺-fuyao::item` | Pool response's business-record array, mapped from `data.item`. |

Two entries are project output paths and are removed from the upstream-field queue:

| Identity | Resolution | Meaning |
| --- | --- | --- |
| `同花顺-fuyao::anomaly_list` | `disproved / collector_output_container` | Project list container at `market.anomaly_list`, populated from the API's `data.item[]`. |
| `同花顺-fuyao::count_captured` | `disproved / project_derived_capture_output` | Project count of the returned pool `item` array (`len(items)`), not a provider field or total-result count. |

The Fuyao unverified count is reduced from 47 to 37. No cross-source `mappings` or same-source aliases were added. No collector routing or raw sample was changed.

## Official contract and implementation lineage

The provider's live [complete API contract](https://fuyao.aicubes.cn/llms-full.txt) was checked on 2026-11-27. Relevant sections define the anomaly-analysis list fields, the `limit-up-pool` / `limit-down-pool` / `limit-break-pool` response structures, auction and valuation identity fields, and the shared financial-statement fields. A compact paraphrased excerpt with exact endpoint locators is recorded in [`20261127_fuyao_active_capture_fields_official_contract.md`](../research/20261127_fuyao_active_capture_fields_official_contract.md).

Project path mapping was checked in [`sc_fuyao.py`](../../../stock_common/sc_fuyao.py), [`capture_verified_collectors.py`](../../../scripts/capture_verified_collectors.py), and [`capture_catalog.py`](../../../scripts/capture_catalog.py):

- Pool output paths are `market.limit_up_pool`, `market.limit_down_pool`, and `market.limit_break_pool`. The adapter retains provider `data.item` and `data.pagination`; the collector copies `pagination.total`, preserves `item`, and computes `count_captured` from the current returned list.
- The anomaly endpoint's `data.item[]` records are returned by the adapter and saved by the collector under `market.anomaly_list`. The output key is project-owned; individual `stock_name` and `thscode` members are provider fields.
- Financial statement rows retain provider `currency`, `period`, `thscode`, and `ticker` keys in the `stocks.*.financials.*[]` paths.
- `name`, `thscode`, and `ticker` also occur in the exact captured pool, benchmark, snapshot, valuation, and final-auction paths listed by the path audit. Their meanings remain limited to the endpoint-defined security name and identifiers; the keys are not mapped to other sources.

## Retained-sample audit

The path and capture-batch audit is reproducible from [`the per-batch CSV`](../research/20261127_fuyao_active_capture_field_audit.csv), [`the exact-path CSV`](../research/20261127_fuyao_active_capture_field_paths.csv), and [`the audit manifest`](../research/20261127_fuyao_active_capture_field_audit.json). The per-batch CSV stores canonical LF SHA-256 values for every raw/meta pair; the manifest records the hashes of both CSVs.

- The audit covers 25 retained `raw_fuyao.json` / `meta.json` pairs from data-date folders `20261015` through `20261126`. All 25 folder dates match `meta.data_date`, and all 25 source-level Fuyao statuses are `ok`. The metadata does not instrument wire-request counts, and its unit-level status is based on output shape; these batches are not claimed to be 25 independent network fetches.
- There are 48 distinct exact output paths for the 10 reviewed keys. `name` occurs 3,758 times across the three pools, short-term benchmark, valuation and final-auction paths. The two stock-name keys have separate endpoint-defined meanings: 3,699 `stock_name` values in anomaly records versus the `name` paths.
- The anomaly output path occurs in all 25 batches; 20 batches contain records, totaling 3,699 records, each with a `stock_name` and a `thscode`. The other five are empty-list observations, not missing field definitions.
- The three pool paths contain 1,446 limit-up, 509 limit-down and 740 limit-break records. Across 74 observed pool outputs, `count_captured` equals the current `item` length in all 74. `total` is present and non-null in 71 outputs; on the initial `20261015` outputs it is null and is not treated as zero. A missing provider pagination total remains unknown rather than being replaced with the captured-page count.
- The audit found one source-data completeness exception: `market.limit_down_pool.item[]` for `萃华退` (`ticker=002731`) on `20261026` has an empty `thscode`. All other nonempty `thscode` values have the documented full-code shape, all tickers have six digits, and every available code/ticker pair agrees on its six-digit prefix. The source value is preserved and no exchange suffix is inferred.
- The financial paths contain 12,868 repeated historical row observations; every observed `currency` is `CNY`, and observed `period` values are `annual` or `quarterly`. These repeated capture snapshots are not independent financial reporting periods.
- Valuation and final-auction each contribute 460 rows with `name`, `ticker`, and `thscode`; the short-term benchmark contributes 143 rows. These support output-path coverage and contract-key correspondence, not date qualification or cross-source matching.

## Date and evidence boundary

Per-unit `source_as_of_date` is unconfirmed for the anomaly, benchmark, pool, valuation and final-auction endpoints in the audited batches. For pool requests, `date_ms` is a requested trade date; it is not independent proof of the response date. The source-level `meta.sources.fuyao.as_of_date` is not applied to these individual endpoints. The audit therefore supports stable field identity, response shape, collector lineage and project derivation only. It does not use these samples as formal collision inputs, date witnesses, cross-source equality evidence, or proof of event/report dates.
