import pathlib
import os
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
os.environ.setdefault("TRAM_TICH_CUC_PAGE_ACCESS_TOKEN", "test-token")

from scripts.tram_tich_cuc_publisher import (
    FacebookPublishPermissionError,
    parse_graph_response,
    validate_page_can_publish,
)


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, response):
        self.response = response

    def get(self, *args, **kwargs):
        return self.response


class TramTichCucPublisherTests(unittest.TestCase):
    def test_permission_error_is_explicit_when_page_cannot_publish(self):
        with self.assertRaises(FacebookPublishPermissionError) as ctx:
            validate_page_can_publish(FakeSession(FakeResponse(200, {
                "id": "1510006125521990",
                "can_post": False,
            })), "page-token")

        self.assertIn("can_post=false", str(ctx.exception))

    def test_valid_page_can_publish_passes(self):
        self.assertEqual(
            validate_page_can_publish(FakeSession(FakeResponse(200, {
                "id": "1510006125521990",
                "can_post": True,
            })), "page-token")["id"],
            "1510006125521990",
        )

    def test_graph_error_is_normalized_without_secret(self):
        message = parse_graph_response(FakeResponse(403, {
            "error": {"code": 200, "message": "Permissions error"}
        }))
        self.assertEqual(message, "HTTP 403; Graph error 200: Permissions error")


if __name__ == "__main__":
    unittest.main()
