from math import isclose

from scripts.source_relation_candidates import build_source_relation_review


def _field():
    values = {}
    sample_meta = {}
    for date_index, day in enumerate(("20261201", "20261202", "20261203"), start=1):
        for security_index, security in enumerate(("000001", "600000", "000002"), start=1):
            key = (security, f"T:{day}")
            values[key] = date_index * 10 + security_index
            sample_meta[key] = {
                "domain": "equity",
                "as_of_date": day,
                "as_of_date_origin": "source_as_of",
                "phase": "closed",
            }
    return {
        "vals": values,
        "sample_meta": sample_meta,
        "is_low_information": False,
        "is_date_value_candidate": False,
    }


def test_source_relation_review_compares_only_same_confirmed_provider_clients():
    field = _field()
    store = {
        "tdx.close": field,
        "eltdx.close": _field(),
        "fuyao.close": _field(),
        "market_sources.close": _field(),
    }
    families = {
        "tdx": "tdx",
        "eltdx": "tdx",
        "fuyao": "tonghuashun",
        "market_sources": None,
    }

    review = build_source_relation_review(
        store,
        source_of=lambda field_id: field_id.split(".", 1)[0],
        code_of=lambda field_id: field_id.split(".", 1)[1],
        family_of=families.get,
        sample_eligible=lambda _info, _key: True,
        is_close=lambda left, right, strict=False: (
            left == right if strict else isclose(left, right)
        ),
    )

    assert review["comparison_scope"] == "same_confirmed_provider_family_only"
    assert review["eligible_same_provider_pair_count"] == 1
    assert review["excluded_different_provider_pair_count"] == 2
    assert review["excluded_unconfirmed_provider_pair_count"] == 3
    assert review["source_pair_count"] == 1
    assert (review["rows"][0]["left_source"], review["rows"][0]["right_source"]) == (
        "eltdx",
        "tdx",
    )
    assert review["rows"][0]["observed_relation"] == "possible_duplicate_route_on_observed_scope"
    assert review["rows"][0]["lineage_relation"] == "same_confirmed_provider_family"
    assert "提供方族身份来自已核实的来源谱系" in review["rows"][0]["interpretation"]


def test_source_relation_review_discovers_exact_values_across_different_paths_only_in_family():
    field = _field()
    store = {
        "tdx.quote_full.price": field,
        "eltdx.quote_snapshot.last_price": _field(),
        # Equal values from another provider must not enter the TDX route review.
        "fuyao.quote.latest": _field(),
    }
    families = {"tdx": "tdx", "eltdx": "tdx", "fuyao": "tonghuashun"}

    review = build_source_relation_review(
        store,
        source_of=lambda field_id: field_id.split(".", 1)[0],
        code_of=lambda field_id: field_id.split(".", 1)[1],
        family_of=families.get,
        sample_eligible=lambda _info, _key: True,
        is_close=lambda left, right, strict=False: (
            left == right if strict else isclose(left, right)
        ),
    )

    assert review["eligible_same_provider_pair_count"] == 1
    assert review["excluded_different_provider_pair_count"] == 2
    assert review["source_pair_count"] == 1
    row = review["rows"][0]
    assert row["shared_field_path_count"] == 0
    assert row["cross_path_value_candidate_count"] == 1
    assert row["strong_cross_path_value_match_count"] == 1
    candidate = row["cross_path_value_candidates"][0]
    assert {
        (candidate["left_code"], candidate["right_code"]),
        (candidate["right_code"], candidate["left_code"]),
    } == {
        ("quote_full.price", "quote_snapshot.last_price"),
        ("quote_snapshot.last_price", "quote_full.price"),
    }
    assert candidate["strong_path_evidence"] is True


def test_source_relation_review_does_not_map_date_values_across_different_paths():
    date_field = _field()
    date_field["is_date_value_candidate"] = True
    store = {
        "tdx.quote_full.trade_date": date_field,
        "eltdx.quote_snapshot.date": {
            **_field(),
            "is_date_value_candidate": True,
        },
    }

    review = build_source_relation_review(
        store,
        source_of=lambda field_id: field_id.split(".", 1)[0],
        code_of=lambda field_id: field_id.split(".", 1)[1],
        family_of={"tdx": "tdx", "eltdx": "tdx"}.get,
        sample_eligible=lambda _info, _key: True,
        is_close=lambda left, right, strict=False: (
            left == right if strict else isclose(left, right)
        ),
    )

    assert review["source_pair_count"] == 0


def test_source_relation_review_reports_same_capture_batch_without_confirming_data_date():
    left = _field()
    right = _field()
    for info in (left, right):
        for meta in info["sample_meta"].values():
            meta.update(
                {
                    "as_of_date_origin": "capture_folder",
                    "capture_folder": "20261203",
                    "capture_date": "20261203",
                    "captured_at": "2026-12-03T20:45:17+08:00",
                }
            )
    store = {
        "tdx.quote_full.price": left,
        "eltdx.quote_snapshot.last_price": right,
    }

    review = build_source_relation_review(
        store,
        source_of=lambda field_id: field_id.split(".", 1)[0],
        code_of=lambda field_id: field_id.split(".", 1)[1],
        family_of={"tdx": "tdx", "eltdx": "tdx"}.get,
        sample_eligible=lambda _info, _key: True,
        is_close=lambda left, right, strict=False: (
            left == right if strict else isclose(left, right)
        ),
    )

    candidate = review["rows"][0]["cross_path_value_candidates"][0]
    assert candidate["date_qualification"] == "same_capture_batch_only"
    assert candidate["source_date_confirmed"] is False
    assert candidate["strong_path_evidence"] is False
    assert review["rows"][0]["cross_path_value_relation"] == "capture_batch_exact_values"


def test_source_relation_review_rejects_unconfirmed_values_from_different_capture_batches():
    left = _field()
    right = _field()
    for meta in left["sample_meta"].values():
        meta.update(
            {
                "as_of_date_origin": "capture_folder",
                "capture_folder": "20261203",
                "capture_date": "20261203",
                "captured_at": "2026-12-03T20:45:17+08:00",
            }
        )
    for meta in right["sample_meta"].values():
        meta.update(
            {
                "as_of_date_origin": "capture_folder",
                "capture_folder": "20261204",
                "capture_date": "20261204",
                "captured_at": "2026-12-04T20:45:17+08:00",
            }
        )
    store = {
        "tdx.quote_full.price": left,
        "eltdx.quote_snapshot.last_price": right,
    }

    review = build_source_relation_review(
        store,
        source_of=lambda field_id: field_id.split(".", 1)[0],
        code_of=lambda field_id: field_id.split(".", 1)[1],
        family_of={"tdx": "tdx", "eltdx": "tdx"}.get,
        sample_eligible=lambda _info, _key: True,
        is_close=lambda left, right, strict=False: (
            left == right if strict else isclose(left, right)
        ),
    )

    assert review["source_pair_count"] == 0
