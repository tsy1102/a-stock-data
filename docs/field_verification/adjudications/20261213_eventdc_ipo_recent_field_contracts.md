# Eastmoney event_dc recent IPO and convertible field contracts — 2026-12-13

## Scope and evidence

This review fixes two gaps in the event-data evidence chain: routine capture called the unsorted `ipo_calendar()` page, and `audit_field_completeness.py` did not inspect either top-level `event_dc` collection. The first page was sorted by security code and returned 20 IPO records from 1988–1993. The retained 2026-12-08 snapshot contains 151 IPO response paths and 72 convertible-bond response paths, while the registry contained only 57 and 31 respectively. The resulting raw-only paths were 94 for IPO and 41 for convertible bonds.

On Sunday 2026-12-13 at 00:17:05 UTC, one read-only call through the project adapter `ipo_calendar_recent(40)` returned 40 recent IPO rows. It exposed the same 151 API field paths as the retained 2026-12-08 response. The request was research-only: it was not written to a daily capture directory, assigned an `as_of_date`, or admitted to daily market-price collision samples. The selected sample is preserved in [the round 177 CSV](../research/20261213_eventdc_ipo_recent_sample_round177.csv); the temporary full response is not part of the repository.

The official [Eastmoney IPO page](https://data.eastmoney.com/xg/xg/default.html) identifies its table columns and warns that italicized values are estimates that may change with fundraising, issue quantity, and fees. The page's first-party script is [xglist.js](https://data.eastmoney.com/newstatic/js/xg/xglist.js), fetched on 2026-12-13 at 00:39:03 UTC (80,213 bytes; SHA-256 `001cbfe510009984c8b28151d34c2034f0880335ae154a814c12d70a41a69d78`). It requests `RPTA_APP_IPOAPPLY`, uses the exact raw response keys below, and supplies the page-to-field and fallback logic used by these decisions. It also filters `APPLY_DATE > 2010-01-01`; the project helper now follows that boundary and sorts `APPLY_DATE` descending.

For convertible bonds, the same first-party script's `loadKzzTable()` requests `RPT_BOND_CB_LIST`. Its table labels identify underlying-stock code/name, while `gettip()` explicitly labels `NOTICE_DATE_SH` as the latest redemption notice date, `RECORD_DATE_SH` as the redemption registration date, and maps `REDEEM_TYPE` values 1/2 to partial/full redemption. The official IPO page's convertible-bond table also distinguishes subscription date, lottery-number date, underlying-stock identity, and listing time.

## IPO decisions

`getPriceAndPe()` first reads `PAGE_PREDICT_PRICE1..3` and `PAGE_PREDICT_PE1..3` as price/PE scenarios 1–3. If those page fields are empty, it falls back in order to:

| Page slot | Raw response key | Official front-end role |
| --- | --- | --- |
| price 1 | `PREDICT_ISSUE_PRICE1` | existing verified field |
| price 2 | `PREDICT_ISSUE_PRICE` | predicted issue-price scenario 2 |
| price 3 | `PREDICT_ISSUE_PRICE2` | predicted issue-price scenario 3 |
| P/E 1 | `PREDICT_PE` | predicted issue P/E scenario 1 |
| P/E 2 | `PREDICT_ISSUE_PE` | predicted issue P/E scenario 2 |
| P/E 3 | `PREDICT_PE_THREE` | predicted issue P/E scenario 3 |

The page's third-price tooltip says it is the estimate under a 22.99x issue P/E scenario. The current 40-row sample has 20 nonempty `PREDICT_PE_THREE` values, all 22.99; the three predicted issue-price fields are zero on current upcoming records, and the page code treats zero as an unavailable estimate. Empty or zero values do not prove a zero issue price. The page explicitly labels these as estimates, not final issue prices.

The official frontend uses `PREDICT_ONAPPLY_UPPER` only as a forecast fallback for `ONLINE_APPLY_UPPER` and formats it in units of 10,000 shares. In the current sample, 688815 has predicted and current upper limits of 7,500 shares; 301639 has an estimated 11,500 versus the current 6,500. This supports a forecast quantity, not a same-value alias to the final/current limit.

The frontend's tooltip defines `ONLINE_APPLY_PRICE` as the price supplied by the issuer and lead underwriter to online applicants from preliminary inquiry results, and explicitly says it is not the final issue price. For Beijing listings, its date formatter displays `SELECT_LISTING_DATE` in place of `LISTING_DATE`; the current sample contains 19 such selected listing dates.

`PREDICT_ONFUND_UPPER` remains unverified. The frontend uses it as a forecast fallback in the top-application market-capacity column, but the current sample includes 688815 with raw `PREDICT_ONFUND_UPPER=75000` and `TOP_APPLY_MARKETCAP=7.5`; for 301639 the values are 115000 and 6.5. The values and front-end formatting leave the raw unit and forecast timing unresolved. No unit or formula is inferred from the page's display code.

## Convertible-bond decisions

The first-party script and page establish these exact source-path meanings:

- `CONVERT_STOCK_CODE`: underlying-stock code; the official table labels the column “正股代码” and links it as the underlying quote.
- `SECURITY_SHORT_NAME`: underlying-stock short name; the official table labels the column “正股简称” and links to underlying-stock data.
- `DELIST_DATE`: bond delisting date; the frontend uses it to distinguish currently listed bonds from delisted records.
- `NOTICE_DATE_SH`: latest redemption notice date, shown with that exact tooltip label.
- `RECORD_DATE_SH`: redemption registration date, shown with that exact tooltip label.
- `REDEEM_TYPE`: redemption type; code 1 means partial redemption and code 2 means full redemption.

These are source-local Eastmoney `RPT_BOND_CB_LIST` meanings. No cross-provider mappings are created.

## Changes and limits

- Routine `event_dc` capture now uses the existing `ipo_calendar_recent(40)` helper; this changes row selection, not request count or raw collection name. The helper matches the official 2010 date filter and descending application-date sort.
- The completeness audit now reads `ipo_calendar[]` and `convertible_bonds[]` separately, excludes adapter trace metadata, and preserves complete array paths.
- The 21 decisions in the paired JSON file register only meanings directly mapped by first-party page/script logic. The other raw-only paths are registered as unverified identities with raw-file evidence; their names are not treated as semantic proof.
- No formal daily capture or intraday request was run. The 2026-12-13 helper response is event research only and has no inferred source data date.
