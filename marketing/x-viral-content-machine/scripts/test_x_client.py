import os
import unittest
from unittest.mock import patch

import x_client


@patch.dict(os.environ, {"TWITTERAPI_IO_API_KEY": "legacy"}, clear=True)
@patch("x_client.requests.get")
class ReadTests(unittest.TestCase):
    def test_new_key_and_cursor(self, get):
        os.environ["BLIPBIRD_API_KEY"] = " separate "
        get.return_value.status_code = 200
        get.return_value.content = b'{"data":{"tweets":[{"id":"123"}]}}'
        body = x_client.api_get("/twitter/user/last_tweets", {"cursor": "a+b"})
        page = x_client.msgspec.json.decode(body, type=x_client.UserTweetsResponse)
        self.assertEqual(page.data.tweets[0].id, "123")
        self.assertEqual(get.call_args.args[0], "https://api.blipbird.com/twitter/user/last_tweets")
        self.assertEqual(get.call_args.kwargs["headers"]["X-API-Key"], "separate")
        self.assertEqual(get.call_args.kwargs["params"]["cursor"], "a+b")
        self.assertFalse(get.call_args.kwargs["allow_redirects"])

    def test_legacy_410_is_terminal(self, get):
        get.return_value.status_code = 410
        with self.assertRaisesRegex(SystemExit, "BLIPBIRD_API_KEY"):
            x_client.api_get("/twitter/tweets", {"tweet_ids": "123"})
        get.assert_called_once()
        self.assertEqual(get.call_args.args[0], "https://api.twitterapi.io/twitter/tweets")
        self.assertEqual(get.call_args.kwargs["headers"]["X-API-Key"], "legacy")

    def test_error_is_not_an_empty_scan(self, get):
        os.environ["BLIPBIRD_API_KEY"] = "new"
        get.return_value.status_code = 200
        get.return_value.content = b'{"status":"error","tweets":[]}'
        with self.assertRaisesRegex(SystemExit, "API error"):
            x_client.api_get("/twitter/tweet/advanced_search", {})
        get.assert_called_once()
