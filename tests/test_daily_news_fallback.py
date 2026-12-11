import os
import unittest
from unittest.mock import patch

os.environ.setdefault("TELEGRAM_BOT_TOKEN", "test-token")
from scripts import daily_news_dispatcher as news


class DailyNewsFallbackTests(unittest.TestCase):
    def test_invalid_gemini_json_uses_only_source_text(self):
        article = {"title": "How attention works <today>",
                   "description": "A sourced summary & practical context.",
                   "source_name": "Example Science"}
        with patch.object(news, "generate_content", return_value="{invalid json"):
            caption = news.synthesize_bulletin_structured(article)
        self.assertIn("How attention works &lt;today&gt;", caption)
        self.assertIn("A sourced summary &amp; practical context.", caption)
        self.assertNotIn("3 Cơ chế cần nhớ", caption)
        self.assertNotIn("Đặt điện thoại", caption)


if __name__ == "__main__":
    unittest.main()
