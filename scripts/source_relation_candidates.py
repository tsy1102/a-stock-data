"""Observed overlap between runtime routes inside a confirmed provider family.

This report is deliberately observational and runs only after provider lineage
confirms both routes belong to one family. Matching values can identify path
overlap worth reviewing, but cannot establish field meaning, complete route
substitutability, or permission to suppress collection.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime
from itertools import combinations
import math
import re
from typing import Any, Callable

from scripts.collision_candidate_methods import _within_rounding_screen
from scripts.temporal_policy import SOURCE_CONFIRMED_DATE_ORIGINS

MIN_INFORMATIVE_PAIRS = 5
MIN_DISTINCT_DATES = 3
MIN_DISTINCT_SECURITIES = 3
MAX_SOURCE_PAIRS = 100
MAX_FIELD_PATHS_PER_PAIR = 40
MAX_CROSS_PATH_CANDIDATES_PER_PAIR = 25
MAX_CROSS_PATH_CONTEXTS_PER_SOURCE = 50_000
MAX_CROSS_PATH_VALUE_POSTINGS_PER_SOURCE = 150_000
MAX_CROSS_PATH_CANDIDATE_PAIRS_PER_SOURCE_PAIR = 5_000
MAX_CAPTURE_BATCH_TIME_GAP_SECONDS = 600


def _as_number(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        text = value.strip().replace(",", "")
        if not text:
            return None
        try:
            return float(text)
        except ValueError:
            return None
    return None


def _missing(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def _date_token(value: Any) -> str | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        text = str(value)
    elif isinstance(value, float) and math.isfinite(value) and value.is_integer():
        text = str(int(value))
    else:
        text = str(value).strip()
    try:
        if re.fullmatch(r"\d{8}", text):
            parsed = date(int(text[:4]), int(text[4:6]), int(text[6:8]))
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            parsed = date.fromisoformat(text)
        else:
            return None
    except ValueError:
        return None
    if not 1900 <= parsed.year <= 2100:
        return None
    return parsed.isoformat()


def _same_observed_value(left: Any, right: Any, is_close: Callable[..., bool]) -> bool:
    left_number = _as_number(left)
    right_number = _as_number(right)
    if left_number is not None and right_number is not None:
        strict = left_number.is_integer() and right_number.is_integer()
        return is_close(left_number, right_number, strict=strict)
    return str(left).strip() == str(right).strip()


def _sample_context_matches(left_meta: dict, right_meta: dict) -> bool:
    if left_meta.get("domain") != right_meta.get("domain"):
        return False
    left_source_day = _date_token(left_meta.get("as_of_date"))
    right_source_day = _date_token(right_meta.get("as_of_date"))
    if not left_source_day or left_source_day != right_source_day:
        return False
    if left_meta.get("phase") not in {"closed", "calendar"}:
        return False
    if left_meta.get("phase") != right_meta.get("phase"):
        return False
    left_confirmed = left_meta.get("as_of_date_origin") in SOURCE_CONFIRMED_DATE_ORIGINS
    right_confirmed = right_meta.get("as_of_date_origin") in SOURCE_CONFIRMED_DATE_ORIGINS
    if left_confirmed and right_confirmed:
        return True
    if left_confirmed != right_confirmed:
        return False
    if (
        not left_meta.get("capture_folder")
        or left_meta.get("capture_folder") != right_meta.get("capture_folder")
        or _date_token(left_meta.get("capture_date")) != _date_token(right_meta.get("capture_date"))
    ):
        return False
    try:
        left_captured_at = datetime.fromisoformat(str(left_meta.get("captured_at")))
        right_captured_at = datetime.fromisoformat(str(right_meta.get("captured_at")))
        capture_gap = abs((left_captured_at - right_captured_at).total_seconds())
    except (TypeError, ValueError):
        return False
    return capture_gap <= MAX_CAPTURE_BATCH_TIME_GAP_SECONDS


def _sample_context_identity(key: Any, meta: dict) -> tuple[Any, ...]:
    """Build a route join key that keeps confirmed dates distinct from batch-only dates."""
    base = (
        key,
        meta.get("domain"),
        _date_token(meta.get("as_of_date")),
        meta.get("phase"),
    )
    if meta.get("as_of_date_origin") in SOURCE_CONFIRMED_DATE_ORIGINS:
        return (*base, "source_date")
    return (
        *base,
        "capture_batch",
        meta.get("capture_folder"),
        _date_token(meta.get("capture_date")),
    )


def _compare_field_path(
    left_id: str,
    right_id: str,
    left: dict,
    right: dict,
    sample_eligible: Callable[[dict, Any], bool],
    is_close: Callable[..., bool],
) -> dict[str, Any]:
    left_values = left.get("vals", {})
    right_values = right.get("vals", {})
    common_keys = set(left_values) & set(right_values)
    left_meta = left.get("sample_meta", {})
    right_meta = right.get("sample_meta", {})
    left_eligible_keys = {
        key
        for key in left_values
        if sample_eligible(left, key)
        and isinstance(left_meta.get(key), dict)
        and left_meta[key].get("as_of_date")
        and left_meta[key].get("phase") in {"closed", "calendar"}
    }

    right_eligible_keys = {
        key
        for key in right_values
        if sample_eligible(right, key)
        and isinstance(right_meta.get(key), dict)
        and right_meta[key].get("as_of_date")
        and right_meta[key].get("phase") in {"closed", "calendar"}
    }
    left_only_sample_count = len(left_eligible_keys - right_eligible_keys)
    right_only_sample_count = len(right_eligible_keys - left_eligible_keys)
    comparable = exact = informative = mismatches = near_matches = 0
    sample_key_dates: set[str] = set()
    source_as_of_dates: set[str] = set()
    securities: set[str] = set()
    source_date_confirmed = True
    context_skips = 0
    mismatch_examples: list[dict[str, Any]] = []
    near_match_examples: list[dict[str, Any]] = []

    for key in sorted(common_keys, key=lambda item: (str(item[1]), str(item[0]))):
        left_sample_meta = left_meta.get(key, {})
        right_sample_meta = right_meta.get(key, {})
        if not (
            sample_eligible(left, key)
            and sample_eligible(right, key)
            and _sample_context_matches(left_sample_meta, right_sample_meta)
        ):
            context_skips += 1
            continue
        if (
            left_sample_meta.get("as_of_date_origin") not in SOURCE_CONFIRMED_DATE_ORIGINS
            or right_sample_meta.get("as_of_date_origin") not in SOURCE_CONFIRMED_DATE_ORIGINS
        ):
            source_date_confirmed = False
        left_value = left_values[key]
        right_value = right_values[key]
        comparable += 1
        sample_key_dates.add(str(key[1]))
        source_as_of_dates.add(str(left_sample_meta["as_of_date"]))
        securities.add(str(key[0]).split("#event:", 1)[0])
        if not (_missing(left_value) and _missing(right_value)) and not (
            _as_number(left_value) == 0 and _as_number(right_value) == 0
        ):
            informative += 1
        left_date = _date_token(left_value)
        right_date = _date_token(right_value)
        if left_date is not None and right_date is not None:
            exact_value = left_date == right_date
        elif (left.get("is_date_value_candidate") or right.get("is_date_value_candidate")) and (
            left_date is not None or right_date is not None
        ):
            exact_value = False
        else:
            exact_value = _same_observed_value(left_value, right_value, is_close)
        if exact_value:
            exact += 1
        else:
            mismatches += 1
            if len(mismatch_examples) < 5:
                mismatch_examples.append(
                    {
                        "security": str(key[0]),
                        "sample_date": str(key[1]),
                        "left": left_value,
                        "right": right_value,
                    }
                )
            if not (left.get("is_date_value_candidate") or right.get("is_date_value_candidate")):
                left_number = _as_number(left_value)
                right_number = _as_number(right_value)
                if (
                    left_number is not None
                    and right_number is not None
                    and _within_rounding_screen(left_number, right_number)
                ):
                    near_matches += 1
                    if len(near_match_examples) < 5:
                        absolute_error = abs(left_number - right_number)
                        near_match_examples.append(
                            {
                                "security": str(key[0]),
                                "sample_date": str(key[1]),
                                "left": left_number,
                                "right": right_number,
                                "absolute_error": absolute_error,
                                "relative_error": absolute_error
                                / max(abs(left_number), abs(right_number)),
                            }
                        )

    low_information = bool(left.get("is_low_information") or right.get("is_low_information"))
    strong = (
        mismatches == 0
        and context_skips == 0
        and informative >= MIN_INFORMATIVE_PAIRS
        and len(sample_key_dates) >= MIN_DISTINCT_DATES
        and len(securities) >= MIN_DISTINCT_SECURITIES
        and source_date_confirmed
        and left_only_sample_count == 0
        and right_only_sample_count == 0
        and not low_information
    )
    return {
        "left": left_id,
        "right": right_id,
        "common_sample_count": comparable,
        "left_only_sample_count": left_only_sample_count,
        "right_only_sample_count": right_only_sample_count,
        "exact_sample_count": exact,
        "informative_sample_count": informative,
        "mismatch_count": mismatches,
        "rounding_near_match_sample_count": near_matches,
        "context_skipped_count": context_skips,
        "low_information_path": low_information,
        "distinct_sample_key_dates": sorted(sample_key_dates),
        "distinct_source_as_of_dates": sorted(source_as_of_dates),
        "distinct_security_count": len(securities),
        "strong_path_evidence": strong,
        "source_date_confirmed": source_date_confirmed,
        "mismatch_examples": mismatch_examples,
        "rounding_near_match_examples": near_match_examples,
    }


def _cross_path_value_key(value: Any, info: dict) -> tuple[str, Any] | None:
    """Return a conservative scalar key for same-provider path discovery.

    Dates, zeroes, and blank values are excluded: common dates can have different
    business meanings, while zeroes and blanks create large accidental joins.
    This key discovers exact numeric/text matches only; it never normalizes units.
    """
    if isinstance(value, bool) or _missing(value) or info.get("is_date_value_candidate"):
        return None
    number = _as_number(value)
    if number is not None:
        if not math.isfinite(number) or number == 0:
            return None
        return ("number", number)
    text = str(value).strip()
    if not text:
        return None
    return ("text", text)


def _cross_path_value_candidates(
    left_paths: dict[str, list[tuple[str, dict]]],
    right_paths: dict[str, list[tuple[str, dict]]],
    sample_eligible: Callable[[dict, Any], bool],
    is_close: Callable[..., bool],
) -> tuple[list[dict[str, Any]], int, str | None, int]:
    """Find exact value matches between differently named paths in one provider.

    Candidate discovery joins only the same security/sample key, confirmed source
    date, domain, and phase. It is a route-overlap hint, not a semantic mapping.
    """
    shared_codes = left_paths.keys() & right_paths.keys()

    def eligible_contexts(paths):
        contexts = set()
        for code, entries in paths.items():
            if code in shared_codes:
                continue
            if len(entries) != 1:
                continue
            _field_id, info = entries[0]
            for key in info.get("vals", {}):
                meta = info.get("sample_meta", {}).get(key)
                if not (
                    sample_eligible(info, key)
                    and isinstance(meta, dict)
                    and isinstance(meta.get("domain"), str)
                    and meta.get("domain")
                    and _date_token(meta.get("as_of_date"))
                    and meta.get("phase") in {"closed", "calendar"}
                ):
                    continue
                contexts.add(_sample_context_identity(key, meta))
                if len(contexts) > MAX_CROSS_PATH_CONTEXTS_PER_SOURCE:
                    return None
        return contexts

    left_contexts = eligible_contexts(left_paths)
    right_contexts = eligible_contexts(right_paths)
    if left_contexts is None or right_contexts is None:
        return [], 0, "source_context_limit", 0
    common_contexts = left_contexts & right_contexts
    del left_contexts, right_contexts
    if not common_contexts:
        return [], 0, None, 0

    left_index: dict[tuple[Any, ...], dict[tuple[str, Any], list[tuple[str, dict]]]] = defaultdict(
        lambda: defaultdict(list)
    )
    right_index: dict[tuple[Any, ...], dict[tuple[str, Any], list[tuple[str, dict]]]] = defaultdict(
        lambda: defaultdict(list)
    )

    def index_paths(paths, index):
        postings = 0
        for code, entries in paths.items():
            if code in shared_codes:
                continue
            if len(entries) != 1:
                continue
            field_id, info = entries[0]
            if info.get("is_low_information"):
                continue
            values = info.get("vals", {})
            sample_meta = info.get("sample_meta", {})
            for key, value in values.items():
                meta = sample_meta.get(key)
                if not (
                    sample_eligible(info, key)
                    and isinstance(meta, dict)
                    and _date_token(meta.get("as_of_date"))
                    and meta.get("phase") in {"closed", "calendar"}
                ):
                    continue
                value_key = _cross_path_value_key(value, info)
                if value_key is None:
                    continue
                context_key = _sample_context_identity(key, meta)
                if context_key not in common_contexts:
                    continue
                index[context_key][value_key].append((code, (field_id, info)))
                postings += 1
                if postings > MAX_CROSS_PATH_VALUE_POSTINGS_PER_SOURCE:
                    return False
        return True

    if not index_paths(left_paths, left_index) or not index_paths(right_paths, right_index):
        return [], 0, "value_posting_limit", 0

    support: dict[tuple[str, str], dict[str, Any]] = {}
    ambiguous_value_buckets = 0
    truncated_candidate_observations = 0
    common_index_contexts = left_index.keys() & right_index.keys()
    for context_key in sorted(
        common_index_contexts,
        key=lambda item: (
            str(item[0][1]),
            str(item[0][0]),
            str(item[1]),
            str(item[2]),
            str(item[3]),
        ),
    ):
        left_values = left_index[context_key]
        right_values = right_index[context_key]
        for value_key in sorted(left_values.keys() & right_values.keys(), key=repr):
            left_entries = left_values[value_key]
            right_entries = right_values[value_key]
            if len(left_entries) != 1 or len(right_entries) != 1:
                ambiguous_value_buckets += 1
                continue
            left_code, _left = left_entries[0]
            right_code, _right = right_entries[0]
            if left_code == right_code:
                continue
            pair = (left_code, right_code)
            if pair not in support:
                if len(support) >= MAX_CROSS_PATH_CANDIDATE_PAIRS_PER_SOURCE_PAIR:
                    truncated_candidate_observations += 1
                    continue
                support[pair] = {"count": 0, "dates": set(), "securities": set()}
            pair_support = support[pair]
            pair_support["count"] += 1
            pair_support["dates"].add(str(context_key[0][1]))
            pair_support["securities"].add(str(context_key[0][0]).split("#event:", 1)[0])

    candidate_rows = []
    for (left_code, right_code), pair_support in support.items():
        if (
            pair_support["count"] < MIN_INFORMATIVE_PAIRS
            or len(pair_support["dates"]) < MIN_DISTINCT_DATES
            or len(pair_support["securities"]) < MIN_DISTINCT_SECURITIES
        ):
            continue
        left_entries = left_paths[left_code]
        right_entries = right_paths[right_code]
        if len(left_entries) != 1 or len(right_entries) != 1:
            continue
        left_id, left_info = left_entries[0]
        right_id, right_info = right_entries[0]
        result = _compare_field_path(
            left_id,
            right_id,
            left_info,
            right_info,
            sample_eligible,
            is_close,
        )
        if (
            result["informative_sample_count"] < MIN_INFORMATIVE_PAIRS
            or len(result["distinct_sample_key_dates"]) < MIN_DISTINCT_DATES
            or result["distinct_security_count"] < MIN_DISTINCT_SECURITIES
        ):
            continue
        result.update(
            {
                "left_code": left_code,
                "right_code": right_code,
                "date_qualification": (
                    "source_date_confirmed"
                    if result["source_date_confirmed"]
                    else "same_capture_batch_only"
                ),
                "observed_relation": (
                    "exact_cross_path_match_on_observed_scope"
                    if result["strong_path_evidence"]
                    else "partial_cross_path_value_match"
                ),
                "discovery_match_count": pair_support["count"],
            }
        )
        candidate_rows.append(result)

    candidate_rows.sort(
        key=lambda row: (
            row["strong_path_evidence"],
            row["exact_sample_count"] / max(1, row["common_sample_count"]),
            row["informative_sample_count"],
            -row["mismatch_count"],
            row["left_code"],
            row["right_code"],
        ),
        reverse=True,
    )
    left_match_counts = Counter(row["left_code"] for row in candidate_rows)
    right_match_counts = Counter(row["right_code"] for row in candidate_rows)
    for row in candidate_rows:
        row["ambiguous_path_mapping"] = (
            left_match_counts[row["left_code"]] > 1 or right_match_counts[row["right_code"]] > 1
        )
    del left_index, right_index, common_contexts, support
    return candidate_rows, ambiguous_value_buckets, None, truncated_candidate_observations


def build_source_relation_review(
    store: dict[str, dict],
    source_of: Callable[[str], str],
    code_of: Callable[[str], str],
    family_of: Callable[[str], str | None],
    sample_eligible: Callable[[dict, Any], bool],
    is_close: Callable[..., bool],
    repositories_for_source: Callable[[str], list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    """Compare same-path and differently named value overlap within provider families."""
    by_source: dict[str, dict[str, list[tuple[str, dict]]]] = defaultdict(lambda: defaultdict(list))
    for field_id, info in store.items():
        source = source_of(field_id)
        code = code_of(field_id)
        by_source[source][code].append((field_id, info))

    rows = []
    ambiguous_path_count = 0
    eligible_same_provider_pair_count = 0
    excluded_different_provider_pair_count = 0
    excluded_unconfirmed_provider_pair_count = 0
    for left_source, right_source in combinations(sorted(by_source), 2):
        left_family = family_of(left_source)
        right_family = family_of(right_source)
        if not left_family or not right_family:
            excluded_unconfirmed_provider_pair_count += 1
            continue
        if left_family != right_family:
            excluded_different_provider_pair_count += 1
            continue
        eligible_same_provider_pair_count += 1
        left_paths = by_source[left_source]
        right_paths = by_source[right_source]
        shared_codes = sorted(set(left_paths) & set(right_paths))
        field_rows = []
        ambiguous_codes = []
        for code in shared_codes:
            left_entries = left_paths[code]
            right_entries = right_paths[code]
            if len(left_entries) != 1 or len(right_entries) != 1:
                ambiguous_path_count += 1
                ambiguous_codes.append(code)
                continue
            left_id, left_info = left_entries[0]
            right_id, right_info = right_entries[0]
            field_result = _compare_field_path(
                left_id,
                right_id,
                left_info,
                right_info,
                sample_eligible,
                is_close,
            )
            field_result["code"] = code
            if field_result["common_sample_count"] or field_result["context_skipped_count"]:
                field_rows.append(field_result)

        (
            cross_path_rows,
            cross_path_ambiguous,
            cross_path_skip_reason,
            cross_path_truncated_pairs,
        ) = _cross_path_value_candidates(
            left_paths,
            right_paths,
            sample_eligible,
            is_close,
        )

        comparable_paths = [row for row in field_rows if row["common_sample_count"]]
        if (
            not comparable_paths
            and not any(row["context_skipped_count"] for row in field_rows)
            and not cross_path_rows
            and not cross_path_skip_reason
        ):
            continue
        mismatched_paths = [row for row in comparable_paths if row["mismatch_count"]]
        near_match_paths = [
            row for row in comparable_paths if row["rounding_near_match_sample_count"]
        ]
        strong_paths = [row for row in comparable_paths if row["strong_path_evidence"]]
        left_unique_paths = sorted(set(left_paths) - set(right_paths))
        right_unique_paths = sorted(set(right_paths) - set(left_paths))
        if left_family and right_family and left_family == right_family:
            lineage_relation = "same_confirmed_provider_family"
        elif left_family and right_family:
            lineage_relation = "different_confirmed_provider_families"
        else:
            lineage_relation = "provider_relation_unconfirmed"

        if mismatched_paths:
            mismatch_samples = sum(row["mismatch_count"] for row in mismatched_paths)
            near_match_samples = sum(
                row["rounding_near_match_sample_count"] for row in mismatched_paths
            )
            observed_relation = (
                "rounding_near_match_candidate"
                if mismatch_samples == near_match_samples
                else "observed_value_differences"
            )
        elif (
            strong_paths
            and len(strong_paths) == len(shared_codes)
            and not ambiguous_codes
            and not left_unique_paths
            and not right_unique_paths
        ):
            observed_relation = "possible_duplicate_route_on_observed_scope"
        elif strong_paths:
            observed_relation = "partial_overlap_candidate"
        else:
            observed_relation = "insufficient_aligned_evidence"

        field_rows.sort(
            key=lambda row: (
                row["strong_path_evidence"],
                -row["mismatch_count"],
                row["informative_sample_count"],
                row["code"],
            ),
            reverse=True,
        )
        rows.append(
            {
                "left_source": left_source,
                "right_source": right_source,
                "left_provider_family": left_family,
                "right_provider_family": right_family,
                "left_repositories": (
                    repositories_for_source(left_source) if repositories_for_source else []
                ),
                "right_repositories": (
                    repositories_for_source(right_source) if repositories_for_source else []
                ),
                "lineage_relation": lineage_relation,
                "observed_relation": observed_relation,
                "left_field_path_count": len(left_paths),
                "right_field_path_count": len(right_paths),
                "shared_field_path_count": len(shared_codes),
                "ambiguous_field_path_count": len(ambiguous_codes),
                "comparable_field_path_count": len(comparable_paths),
                "strong_matching_field_path_count": len(strong_paths),
                "mismatched_field_path_count": len(mismatched_paths),
                "mismatch_sample_count": sum(row["mismatch_count"] for row in field_rows),
                "rounding_near_match_field_path_count": len(near_match_paths),
                "rounding_near_match_sample_count": sum(
                    row["rounding_near_match_sample_count"] for row in field_rows
                ),
                "context_skipped_sample_count": sum(
                    row["context_skipped_count"] for row in field_rows
                ),
                "left_unique_field_path_count": len(left_unique_paths),
                "right_unique_field_path_count": len(right_unique_paths),
                "field_paths": field_rows[:MAX_FIELD_PATHS_PER_PAIR],
                "ambiguous_field_paths": ambiguous_codes[:MAX_FIELD_PATHS_PER_PAIR],
                "field_path_details_truncated": max(0, len(field_rows) - MAX_FIELD_PATHS_PER_PAIR),
                "cross_path_value_candidate_count": len(cross_path_rows),
                "strong_cross_path_value_match_count": sum(
                    row["strong_path_evidence"] for row in cross_path_rows
                ),
                "unambiguous_strong_cross_path_value_match_count": sum(
                    row["strong_path_evidence"] and not row["ambiguous_path_mapping"]
                    for row in cross_path_rows
                ),
                "capture_batch_only_exact_match_count": sum(
                    row["date_qualification"] == "same_capture_batch_only"
                    and row["mismatch_count"] == 0
                    for row in cross_path_rows
                ),
                "cross_path_value_relation": (
                    "strong_exact_values"
                    if any(row["strong_path_evidence"] for row in cross_path_rows)
                    else (
                        "capture_batch_exact_values"
                        if any(
                            not row["source_date_confirmed"] and row["mismatch_count"] == 0
                            for row in cross_path_rows
                        )
                        else (
                            "partial_exact_values"
                            if cross_path_rows
                            else (
                                f"not_evaluated_{cross_path_skip_reason}"
                                if cross_path_skip_reason
                                else "none"
                            )
                        )
                    )
                ),
                "cross_path_value_candidates": cross_path_rows[:MAX_CROSS_PATH_CANDIDATES_PER_PAIR],
                "cross_path_value_candidate_details_truncated": max(
                    0, len(cross_path_rows) - MAX_CROSS_PATH_CANDIDATES_PER_PAIR
                ),
                "ambiguous_cross_path_value_bucket_count": cross_path_ambiguous,
                "cross_path_candidate_observations_truncated": cross_path_truncated_pairs,
                "cross_path_skip_reason": cross_path_skip_reason,
                "interpretation": (
                    "同名路径或异名路径值匹配只表示所列同提供方样本范围内的观测关系；"
                    "提供方族身份来自已核实的来源谱系；数值一致不证明字段语义相同、接口完整可替代或可以停采。"
                ),
            }
        )

    rows.sort(
        key=lambda row: (
            row["observed_relation"] == "possible_duplicate_route_on_observed_scope",
            row["strong_matching_field_path_count"],
            -row["mismatched_field_path_count"],
            row["shared_field_path_count"],
            row["left_source"],
            row["right_source"],
        ),
        reverse=True,
    )
    return {
        "status": "available",
        "source_pair_count": len(rows),
        "source_pair_details_retained": min(len(rows), MAX_SOURCE_PAIRS),
        "source_pair_details_truncated": max(0, len(rows) - MAX_SOURCE_PAIRS),
        "ambiguous_path_count": ambiguous_path_count,
        "comparison_scope": "same_confirmed_provider_family_only",
        "eligible_same_provider_pair_count": eligible_same_provider_pair_count,
        "excluded_different_provider_pair_count": excluded_different_provider_pair_count,
        "excluded_unconfirmed_provider_pair_count": excluded_unconfirmed_provider_pair_count,
        "thresholds": {
            "minimum_informative_samples_per_field_path": MIN_INFORMATIVE_PAIRS,
            "minimum_distinct_sample_key_dates_per_field_path": MIN_DISTINCT_DATES,
            "minimum_distinct_securities_per_field_path": MIN_DISTINCT_SECURITIES,
            "minimum_cross_path_exact_matches": MIN_INFORMATIVE_PAIRS,
            "cross_path_dates_are_excluded": True,
            "cross_path_zero_values_are_excluded": True,
            "maximum_cross_path_contexts_per_source": MAX_CROSS_PATH_CONTEXTS_PER_SOURCE,
            "maximum_cross_path_value_postings_per_source": MAX_CROSS_PATH_VALUE_POSTINGS_PER_SOURCE,
            "maximum_cross_path_candidate_pairs_per_source_pair": MAX_CROSS_PATH_CANDIDATE_PAIRS_PER_SOURCE_PAIR,
            "maximum_capture_batch_time_gap_seconds": MAX_CAPTURE_BATCH_TIME_GAP_SECONDS,
        },
        "cross_path_budget_limited_source_pair_count": sum(
            row.get("cross_path_skip_reason") is not None for row in rows
        ),
        "automatic_collection_suppression": False,
        "rows": rows[:MAX_SOURCE_PAIRS],
        "interpretation": (
            "本节先按已确认的同一提供方族分组，再比较同名完整路径及同股票、样本键、来源日期和阶段下的"
            "异名路径精确值重叠；跨提供方与来源血缘未确认的配对已排除。异名值仅生成路线字段候选，"
            "不代表业务释义。只有完成接口级覆盖核对、保留唯一字段并设置复验后，"
            "才能判断重复、互补或可替代并调整采集路由；本报告不自动停采，也不裁定字段语义。"
        ),
    }
