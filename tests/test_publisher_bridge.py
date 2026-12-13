import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from scripts.publisher_bridge_service import (
    format_process_failure,
    is_retryable_failure,
    write_json_response,
)


class FakeProcess:
    returncode = 1
    stderr = "Permission denied: pages_manage_posts"
    stdout = "started publisher"


class BrokenPipeWriter:
    def write(self, _payload):
        raise BrokenPipeError()


class FakeHandler:
    wfile = BrokenPipeWriter()

    def send_response(self, _status):
        pass

    def send_header(self, *_args):
        pass

    def end_headers(self):
        pass


class PublisherBridgeTests(unittest.TestCase):
    def test_failure_message_keeps_child_stderr(self):
        message = format_process_failure("tram_tich_cuc", FakeProcess())
        self.assertIn("tram_tich_cuc", message)
        self.assertIn("pages_manage_posts", message)

    def test_broken_pipe_does_not_raise_when_client_disconnects(self):
        write_json_response(FakeHandler(), 500, {"status": "error"})

    def test_permission_failures_are_not_retried(self):
        self.assertFalse(is_retryable_failure(FakeProcess()))


if __name__ == "__main__":
    unittest.main()
