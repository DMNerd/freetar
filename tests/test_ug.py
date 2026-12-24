import json
import unittest
from datetime import timedelta
from html import escape
from unittest.mock import Mock, patch

from freetar.ug import Search, TRIES
from freetar.utils import FreetarError


def page(content):
    html = f'<div class="js-store" data-content="{escape(json.dumps({"store": {"page": content}}))}"></div>'
    return Mock(status_code=200, text=html, elapsed=timedelta(seconds=1))


RESULT = {"artist_name": "Nobody", "song_name": "Test Song", "tab_url": "https://example.com/tab/nobody/test-1",
          "artist_url": "", "type": "Chords", "version": 1, "votes": 3, "rating": 4.5}
GOOD = page({"data": {"results": [RESULT], "pagination": {"total": 1, "current": 1}}})
OTHER = page({"experiments": {}})


class PageWithoutData(unittest.TestCase):
    def test_asks_again(self):
        with patch("freetar.ug.requests.get", side_effect=[OTHER, page({}), GOOD]) as get:
            self.assertEqual(Search("test", 1).results[0].song_name, "Test Song")
        self.assertEqual(get.call_count, 3)

    def test_asks_once_when_the_page_is_fine(self):
        with patch("freetar.ug.requests.get", side_effect=[GOOD]) as get:
            Search("test", 1)
        self.assertEqual(get.call_count, 1)

    def test_gives_up_with_a_clear_message(self):
        with patch("freetar.ug.requests.get", return_value=OTHER) as get:
            with self.assertRaisesRegex(FreetarError, "Please try again"):
                Search("test", 1)
        self.assertEqual(get.call_count, TRIES)


if __name__ == "__main__":
    unittest.main()
