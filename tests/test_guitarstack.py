import json
import os
import unittest
from datetime import timedelta
from html import escape
from unittest.mock import Mock, patch

with patch.dict(os.environ, {"FREETAR_GUITARSTACK_URL": "https://songs.example.com/", "FREETAR_CACHING": "off"}):
    from freetar import backend

SONG = {
    "tab": {"artist_name": "Nobody", "song_name": "Test Song", "version": 1, "type": "Chords", "rating": 5,
            "tab_url": "https://tabs.ultimate-guitar.com/tab/nobody/test-song-chords-1", "artist_url": "", "votes": 3},
    "tab_view": {"wiki_tab": {"content": "[tab][ch]Am[/ch]\r\nla la la[/tab]"}, "ug_difficulty": "novice",
                 "applicature": {}, "versions": [], "meta": {"capo": 2, "tuning": {"name": "Standard", "value": "E A D G B E"}}},
}


class SaveButton(unittest.TestCase):

    def song_page(self):
        data = escape(json.dumps({"store": {"page": {"data": SONG}}}))
        answer = Mock(status_code=200, text=f'<div class="js-store" data-content="{data}"></div>', elapsed=timedelta(seconds=1))
        with patch("freetar.ug.requests.get", return_value=answer):
            res = backend.app.test_client().get("/tab/nobody/test-song-chords-1")
        self.assertEqual(res.status_code, 200)
        return res.get_data(as_text=True)

    def test_the_song_page_hands_the_song_over(self):
        html = self.song_page()
        self.assertRegex(html, r'<a[^>]*id="?guitarstack"?[^>]*>Save to Guitarstack</a>')
        self.assertIn("https://songs.example.com/songs/new", html)
        self.assertIn("#text=", html)
        # What the button reads
        self.assertRegex(html, r'class="?(?:[^">]* )?tab[ ">]')
        for fact in ["Test Song", "Nobody", "la&nbsp;la"]:
            self.assertIn(fact, html)


if __name__ == "__main__":
    unittest.main()
