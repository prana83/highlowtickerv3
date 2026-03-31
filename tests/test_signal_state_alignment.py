from datetime import datetime
from zoneinfo import ZoneInfo


ET = ZoneInfo("America/New_York")


def test_signal_state_requires_timeframe_alignment_for_trend():
    from app import compute_signal_state

    signal = compute_signal_state(
        {"20m": 12, "5m": 5, "1m": 2, "30s": 1},
        {"20m": 4, "5m": 4, "1m": 4, "30s": 0},
        tracked_count=100,
        volume_spike_count=3,
        now=datetime(2026, 3, 23, 11, 0, tzinfo=ET),
    )

    assert signal["regime"] == "Chop"


def test_signal_state_suppresses_trend_during_opening_warmup():
    from app import compute_signal_state

    signal = compute_signal_state(
        {"20m": 18, "5m": 9, "1m": 7, "30s": 4},
        {"20m": 3, "5m": 1, "1m": 1, "30s": 0},
        tracked_count=100,
        volume_spike_count=4,
        now=datetime(2026, 3, 23, 9, 35, tzinfo=ET),
    )

    assert signal["opening_warmup"] is True
    assert signal["regime"] == "Directional"


def test_signal_state_requires_clear_opposing_backdrop_for_reversal():
    from app import compute_signal_state

    signal = compute_signal_state(
        {"20m": 8, "5m": 6, "1m": 9, "30s": 5},
        {"20m": 6, "5m": 1, "1m": 1, "30s": 0},
        tracked_count=100,
        volume_spike_count=2,
        now=datetime(2026, 3, 23, 11, 0, tzinfo=ET),
    )

    assert signal["regime"] == "Directional"
