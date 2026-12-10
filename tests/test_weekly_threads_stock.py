from datetime import date
import sys
from types import SimpleNamespace

from PIL import Image

sys.modules.setdefault("buffer_config", SimpleNamespace(BUFFER_TOKEN="test-token"))
from scripts import threads_daily_autopilot as threads


def test_weekly_threads_cards_are_prepared_locally(tmp_path, monkeypatch):
    monkeypatch.setattr(threads, "WEEKLY_STOCK_DIR", tmp_path)
    monkeypatch.setattr(threads, "send_admin_message", lambda message: True)
    assert threads.prepare_week(date(2026, 12, 11)) is True
    files = list(tmp_path.glob("threads-*.jpg"))
    assert len(files) == 14
    assert all(Image.open(path).size == (1080, 1350) for path in files)
