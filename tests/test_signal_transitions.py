from brokers.base import BrokerType
from brokers.manager import BrokerManager


def _make_app():
    from app import HighLowTUI

    manager = BrokerManager(symbols=["SPY"], config={})
    return HighLowTUI(broker_manager=manager, initial_broker=BrokerType.YAHOO)


def test_trend_resume_replaces_brief_chop():
    app = _make_app()

    app._record_signal_change({"regime": "Bear Trend", "score": -0.45}, ts=1_000.0)
    app._record_signal_change({"regime": "Chop", "score": -0.02}, ts=1_003.0)
    app._record_signal_change({"regime": "Bear Trend", "score": -0.41}, ts=1_006.0)

    assert len(app.signal_history) == 2
    assert "Trend Resume" in app.signal_history[0]
    assert "Bear Trend" in app.signal_history[1]


def test_noisy_pause_logs_only_after_delay():
    app = _make_app()

    app._record_signal_change({"regime": "Bull Trend", "score": 0.48}, ts=1_000.0)
    app._record_signal_change({"regime": "Chop", "score": 0.03}, ts=1_003.0)
    app._record_signal_change({"regime": "Chop", "score": 0.02}, ts=1_007.0)

    assert len(app.signal_history) == 1

    app._record_signal_change({"regime": "Chop", "score": 0.01}, ts=1_011.0)

    assert len(app.signal_history) == 2
    assert "Chop" in app.signal_history[0]
    assert "Bull Trend" in app.signal_history[1]


def test_opposite_trend_does_not_become_resume():
    app = _make_app()

    app._record_signal_change({"regime": "Bear Trend", "score": -0.42}, ts=1_000.0)
    app._record_signal_change({"regime": "Idle", "score": 0.00}, ts=1_002.0)
    app._record_signal_change({"regime": "Bull Trend", "score": 0.39}, ts=1_005.0)

    assert len(app.signal_history) == 2
    assert "Bull Trend" in app.signal_history[0]
    assert "Trend Resume" not in app.signal_history[0]


def test_directional_pause_resumes_trend_without_repeating_trend_label():
    app = _make_app()

    app._record_signal_change({"regime": "Bull Trend", "score": 0.44}, ts=1_000.0)
    app._record_signal_change({"regime": "Directional", "score": 0.23}, ts=1_003.0)
    app._record_signal_change({"regime": "Bull Trend", "score": 0.47}, ts=1_006.0)
    app._record_signal_change({"regime": "Bull Trend", "score": 0.49}, ts=1_008.0)

    assert len(app.signal_history) == 2
    assert "Trend Resume" in app.signal_history[0]
    assert "Bull Trend" in app.signal_history[1]
