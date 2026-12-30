from datetime import datetime, timedelta

from src import deduplication
from src.deduplication import DeduplicationEngine


def at(monkeypatch, moment):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return moment

    monkeypatch.setattr(deduplication, "datetime", Clock)


def test_first_alert_is_allowed():
    assert DeduplicationEngine(30).should_alert("UDM-Pro") is True


def test_same_sku_inside_the_window_is_suppressed(monkeypatch):
    engine = DeduplicationEngine(30)
    start = datetime(2026, 1, 1, 12, 0)
    at(monkeypatch, start)
    assert engine.should_alert("UDM-Pro")
    at(monkeypatch, start + timedelta(minutes=29))
    assert not engine.should_alert("UDM-Pro")


def test_same_sku_after_the_window_is_allowed_again(monkeypatch):
    engine = DeduplicationEngine(30)
    start = datetime(2026, 1, 1, 12, 0)
    at(monkeypatch, start)
    assert engine.should_alert("UDM-Pro")
    at(monkeypatch, start + timedelta(minutes=31))
    assert engine.should_alert("UDM-Pro")


def test_sku_case_does_not_matter():
    engine = DeduplicationEngine(30)
    assert engine.should_alert("UDM-Pro")
    assert not engine.should_alert("udm-pro")


def test_different_skus_are_independent():
    engine = DeduplicationEngine(30)
    assert engine.should_alert("UDM-Pro")
    assert engine.should_alert("USW-Lite-8-PoE")


def test_window_zero_disables_deduplication():
    engine = DeduplicationEngine(0)
    assert engine.should_alert("UDM-Pro")
    assert engine.should_alert("UDM-Pro")


def test_clear_one_sku_and_clear_all():
    engine = DeduplicationEngine(30)
    engine.should_alert("a")
    engine.should_alert("b")
    engine.clear("a")
    assert engine.should_alert("a")
    assert not engine.should_alert("b")
    engine.clear()
    assert engine.should_alert("b")


def test_ci_gate_red_proof():
    assert False, "deliberately red: proves a failing check blocks merge"
