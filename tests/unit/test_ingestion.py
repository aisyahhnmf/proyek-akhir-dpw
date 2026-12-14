from datetime import date

import pytest

from src.ingestion.openmeteo import date_windows, request_with_retry
from tests.conftest import FakeResponse


class Sequence:
    def __init__(self, *responses):
        self.responses = list(responses)

    def get(self, *args, **kwargs):
        return self.responses.pop(0)


def test_retry_respects_retry_after():
    waits = []
    session = Sequence(FakeResponse(429, headers={"Retry-After": "7"}), FakeResponse(200, {"ok": 1}))
    assert request_with_retry({}, session=session, sleep=waits.append) == {"ok": 1}
    assert waits == [7]


def test_retry_gives_up():
    session = Sequence(*[FakeResponse(503)] * 3)
    with pytest.raises(RuntimeError):
        request_with_retry({}, session=session, max_attempts=3, sleep=lambda s: None)


def test_windows_cover_range_without_overlap():
    w = list(date_windows(date(2025, 1, 1), date(2025, 1, 10), 4))
    assert w[0] == (date(2025, 1, 1), date(2025, 1, 4))
    assert w[-1] == (date(2025, 1, 9), date(2025, 1, 10))
