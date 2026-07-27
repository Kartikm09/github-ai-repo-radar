import json
import unittest
from http.client import RemoteDisconnected
from unittest.mock import patch

from github_ai_repo_radar.github_client import GitHubApiError, GitHubClient


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return json.dumps({"ok": True}).encode()


class GitHubClientTests(unittest.TestCase):
    @patch("github_ai_repo_radar.github_client.urlopen")
    def test_transient_disconnect_is_retried(self, mocked_urlopen):
        mocked_urlopen.side_effect = [RemoteDisconnected("closed"), FakeResponse()]
        client = GitHubClient(token="test-token", max_retries=1, retry_delay=0)
        self.assertEqual(client.get_json("/example"), {"ok": True})
        self.assertEqual(mocked_urlopen.call_count, 2)

    @patch("github_ai_repo_radar.github_client.urlopen")
    def test_exhausted_disconnect_is_redacted_and_wrapped(self, mocked_urlopen):
        mocked_urlopen.side_effect = RemoteDisconnected("sensitive detail")
        client = GitHubClient(token="test-token", max_retries=1, retry_delay=0)
        with self.assertRaises(GitHubApiError) as context:
            client.get_json("/example")
        self.assertIn("2 attempts", str(context.exception))
        self.assertNotIn("sensitive detail", str(context.exception))


if __name__ == "__main__":
    unittest.main()
