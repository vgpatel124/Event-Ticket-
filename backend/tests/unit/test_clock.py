from datetime import UTC, datetime

from app.core.clock import FixedClock, SystemClock


def test_fixed_clock_always_returns_the_given_moment() -> None:
    moment = datetime(2026, 3, 1, 9, 30, tzinfo=UTC)

    assert FixedClock(moment).now() == moment


def test_system_clock_returns_current_time_in_utc() -> None:
    assert SystemClock().now().tzinfo == UTC
