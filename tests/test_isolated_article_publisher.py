import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

import isolated_article_publisher as publisher


class IsolatedArticlePublisherTests(unittest.TestCase):
    def test_thumbnail_must_stay_in_article_image_directory(self):
        for value in ("/images/articles/../../secret", "/images/other/image.webp", "image.webp"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                publisher._thumbnail_paths({"thumbnail": value})

    def test_published_image_is_recorded_once_for_next_selection(self):
        with tempfile.TemporaryDirectory() as root, patch.object(publisher, "BASE_DIR", root):
            scripts = pathlib.Path(root) / "scripts"
            scripts.mkdir()
            image = pathlib.Path(root) / "public" / "images" / "articles" / "unique.webp"
            image.parent.mkdir(parents=True)
            image.write_bytes(b"unique image")
            article = {"slug": "focus-test", "title": "Focus test"}

            publisher._record_published_image(article, image)
            publisher._record_published_image(article, image)

            data = json.loads((scripts / "used_curated_images.json").read_text(encoding="utf-8"))
            self.assertEqual(len(data["records"]), 1)
            self.assertEqual(data["records"][0]["slug"], "focus-test")
