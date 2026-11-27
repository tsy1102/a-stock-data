# Eastmoney Push2EX normalized runtime aliases

Review date: 2026-11-27 (Asia/Shanghai)

## Decision scope

The collision report saw `push2ex.amplitude_pct` as an unregistered target. This is a project adapter output key, not a new upstream field hypothesis. The same applies to `push2ex.speed`.

The official `getYesterdayZTPool` endpoint is parsed by `get_yesterday_limit_pool()` in `stock_common/sc_datasource/_pools.py`. The adapter projects each response row directly:

| Upstream response key | Runtime output key | Existing Eastmoney source field | Meaning | Unit |
|:--|:--|:--|:--|:--|
| `zf` | `amplitude_pct` | `东财-push2ex::zf` | 振幅 | `%` |
| `zs` | `speed` | `东财-push2ex::zs` | 涨速 | `%` |

The existing source paths `zf` and `zs` are already verified in `field_registry.json`. The adapter uses `_safe_float` without a formula, scaling, or cross-source merge. The exact code mapping is at `_pools.py` lines 326–327. The reviewed adapter file SHA-256 is `F28C827667CB555FC613C49A693984C90469470D60D0CEBE015545F92CD7A597`.

## Archived sample coverage

`docs/field_verification/20261127/raw_push2ex.json` contains 65 rows under `yesterday_limit_pool`; all 65 have both `amplitude_pct` and `speed` keys with numeric values. Every `speed` value is zero in this after-close batch. That constant batch cannot independently establish the meaning of `speed`; the semantic attribution comes from the exact `zs` projection and the already verified `东财-push2ex::zs` source record, not from the observed zeros.

The endpoint response combines previous-session limit-pool attributes (`yfbt`, `ylbc`) with normalized quote values. Therefore this alias adjudication does **not** assign a source actual date to either quote field, infer a shared response date, or alter `as_of_date`. The 2026-11-27 official page check covered the yesterday-pool fields separately; it is not being used as a date witness for these aliases.

## Outcome

Register the two exact runtime paths as Eastmoney Push2EX adapter aliases so they stop re-entering the unknown-field queue. This confirms only the deterministic project-output-to-verified-source-field mapping. It does not claim that Eastmoney publishes these normalized names on the wire, create any cross-source mapping, or establish source freshness.
