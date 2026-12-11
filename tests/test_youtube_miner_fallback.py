import unittest
from unittest.mock import patch

from scripts import youtube_content_miner as miner


class YouTubeMinerFallbackTests(unittest.TestCase):
    def test_habit_exhaustion_falls_back_to_unused_focus_video(self):
        focus_video = {"id": "fresh-focus", "title": "Deep work", "topic": "focus", "views": 100, "channel": "Test"}
        with patch.object(miner, "search_top_video", side_effect=[[], [focus_video]]) as search:
            with patch.object(miner, "fetch_video_transcript", return_value="word " * 100):
                selected = miner.get_best_video_content("habit")
        self.assertEqual(selected["id"], "fresh-focus")
        self.assertEqual(selected["topic"], "focus")
        self.assertEqual(search.call_args_list[0].kwargs, {"topic": "habit", "max_per_channel": 30})
        self.assertEqual(search.call_args_list[1].kwargs, {"topic": "focus", "max_per_channel": 30})

    def test_no_fallback_when_habit_candidate_exists(self):
        habit_video = {"id": "fresh-habit", "title": "Thói quen", "topic": "habit", "views": 100, "channel": "Test"}
        with patch.object(miner, "search_top_video", return_value=[habit_video]) as search:
            with patch.object(miner, "fetch_video_transcript", return_value="word " * 100):
                selected = miner.get_best_video_content("habit")
        self.assertEqual(selected["id"], "fresh-habit")
        search.assert_called_once()


if __name__ == "__main__":
    unittest.main()
