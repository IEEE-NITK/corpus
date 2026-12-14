from datetime import date
from unittest.mock import patch

from django.templatetags.static import static
from django.test import SimpleTestCase

from .models import Event


def make_event(end_date, override=Event.StatusOverride.AUTO):
    return Event(start_date=end_date, end_date=end_date, status_override=override)


@patch("django.utils.timezone.localdate", return_value=date(2026, 10, 3))
class EventStatusTests(SimpleTestCase):
    # today = 2026-10-03, so the recent cutoff (365 days back) is 2025-10-03

    def test_not_finished_is_current(self, _):
        self.assertEqual(make_event(date(2026, 10, 3)).status, "current")
        self.assertEqual(make_event(date(2026, 12, 1)).status, "current")

    def test_ended_within_window_is_recent(self, _):
        self.assertEqual(make_event(date(2026, 10, 2)).status, "recent")
        self.assertEqual(make_event(date(2025, 10, 3)).status, "recent")

    def test_ended_before_window_is_archived(self, _):
        self.assertEqual(make_event(date(2025, 10, 2)).status, "archived")

    def test_override_wins(self, _):
        future = date(2026, 12, 1)
        old = date(2025, 1, 1)
        self.assertEqual(
            make_event(future, Event.StatusOverride.ARCHIVED).status, "archived"
        )
        self.assertEqual(make_event(old, Event.StatusOverride.RECENT).status, "recent")


class EventThumbnailTests(SimpleTestCase):
    def test_thumbnail_url_falls_back_to_default_when_empty(self):
        event = make_event(date(2026, 10, 3))
        self.assertEqual(event.thumbnail_url, static("img/events_default.png"))

    def test_thumbnail_url_returns_media_url_when_present(self):
        event = Event(
            start_date=date(2026, 10, 3),
            end_date=date(2026, 10, 3),
            thumbnail="newsletter/events/thumbnails/poster.png",
        )
        self.assertEqual(event.thumbnail_url, event.thumbnail.url)

    def test_clean_allows_force_recent_without_thumbnail(self):
        event = make_event(date(2026, 10, 3), Event.StatusOverride.RECENT)
        # Should not raise ValidationError
        event.clean()
        