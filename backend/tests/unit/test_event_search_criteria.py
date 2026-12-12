from datetime import UTC, date, datetime

from app.events.criteria import EventSearchCriteria


def test_starts_from_is_midnight_utc_at_the_start_of_date_from() -> None:
    criteria = EventSearchCriteria(date_from=date(2026, 2, 10))

    assert criteria.starts_from() == datetime(2026, 2, 10, tzinfo=UTC)


def test_starts_before_is_midnight_utc_after_date_to_so_the_whole_day_counts() -> None:
    criteria = EventSearchCriteria(date_to=date(2026, 2, 12))

    assert criteria.starts_before() == datetime(2026, 2, 13, tzinfo=UTC)


def test_missing_dates_mean_no_date_limits() -> None:
    criteria = EventSearchCriteria()

    assert criteria.starts_from() is None
    assert criteria.starts_before() is None
