from pathlib import Path

from stock_common import analyze_history


def test_saving_snapshot_preserves_previous_dates(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(analyze_history, "SNAPSHOT_DIR", str(tmp_path))
    previous = []
    for day in range(1, 7):
        path = tmp_path / f"snapshot_202610{day:02d}_sht.json"
        path.write_text('{"stocks": {}}', encoding="utf-8")
        previous.append(path)

    analyze_history.generate_daily_snapshot("sht", {"600519": {"total_score": 75}})

    assert all(path.read_text(encoding="utf-8") == '{"stocks": {}}' for path in previous)
    assert len(list(tmp_path.glob("snapshot_*_sht.json"))) == 7
