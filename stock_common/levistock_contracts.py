"""Local safeguards for Levistock candidate responses with unreliable mappings."""

QUARANTINED_CANDIDATES = {
    "kph_sector_ranking": (
        "client_column_mapping_unverified: amount and stock_count are identical "
        "in 250 archived rows and include negative values"
    ),
}

# AxData uses the same unverified column positions for this KPH endpoint.
QUARANTINED_AXDATA_INTERFACES = {
    "kph_sector_ranking": QUARANTINED_CANDIDATES["kph_sector_ranking"],
}
