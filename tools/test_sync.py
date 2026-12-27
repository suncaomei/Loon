import unittest
from unittest.mock import patch

from check_rules import BASE, ROOT
from mirrors import render, PARSER
import sync
import upstream


class SyncTests(unittest.TestCase):
    def test_sources(self):
        urls = upstream.MIRROR_URLS | set(upstream.TARGETS) | set(upstream.MONITOR.values())
        self.assertTrue(all(upstream.allowed(url) for url in urls))
        self.assertFalse(upstream.allowed("https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/test"))
        self.assertFalse(upstream.allowed("https://raw.githubusercontent.com.example.org/test"))

    def test_mirrors(self):
        paths = upstream.MIRRORS
        published = {p: (ROOT/p).read_text(encoding='utf8') for p in paths}
        inputs = {url: published[p] for p, url in paths.items()}
        for path, url in paths.items():
            if path.endswith('.lpx'):
                for dest, source in paths.items():
                    if dest.endswith('.js'):
                        if '/Sub-Store/release/' in source:
                            source = 'https://github.com/sub-store-org/Sub-Store/releases/latest/download/' + dest.split('/')[-1]
                        inputs[url] = inputs[url].replace(BASE + dest, source)
        self.assertEqual(render(paths, inputs, BASE), published)
        self.assertIn(PARSER, published)
        url = paths['plugins/BoxJS.lpx']
        original = inputs[url]
        for changed in (original.replace('boxjs.net', 'example.org'),
                        original.replace('https://raw.githubusercontent.com/chavyleung/', 'https://example.org/')):
            inputs[url] = changed
            with self.assertRaises(AssertionError):
                render(paths, inputs, BASE)

    def test_personal_rules(self):
        sample = "DOMAIN,host.livekit.cloud\nDOMAIN,www.openai.com\nDOMAIN,new.example.org\nDOMAIN-SUFFIX,livekit.cloud"
        with patch.dict(sync.SOURCES, {"rules/AI.lsr": [("test.list", 1)]}, clear=True), \
             patch.dict(sync.SETTINGS, {"max_drop_percent": 100}):
            content = sync.generate(lambda url: sample)["rules/AI.lsr"]
        self.assertIn("DOMAIN-SUFFIX,openai.com", content)
        self.assertNotIn("DOMAIN,host.livekit.cloud", content)
        self.assertNotIn("DOMAIN-SUFFIX,livekit.cloud", content)
        self.assertNotIn("DOMAIN,www.openai.com", content)
        self.assertIn("DOMAIN,new.example.org", content)

    def test_quixotic(self):
        import quixotic as q
        self.assertEqual(len(q.URLS), 55)
        self.assertEqual(q.destination("telegram", "t.me"), "Telegram")
        self.assertEqual(q.destination("tiktok", "tiktok.com"), "TikTok")
        self.assertEqual(q.destination("games", "store.steampowered.com"), "Steam")
        self.assertEqual(q.destination("socialmedia", "instagram.com"), "Facebook")
        self.assertEqual(list(q.parents("a.b.test")), ["b.test", "test"])
        with self.assertRaises(ValueError):
            q.merge(unittest.mock.Mock(infolist=lambda: []), {}, {})

    def test_invalid_response(self):
        with self.assertRaises(ValueError):
            sync.generate(lambda url: "<html>Access denied</html>")
        with self.assertRaises(ValueError):
            sync.generate(lambda url: "")

    def test_ad_filter(self):
        text = "DOMAIN,ads.example.org\nDOMAIN-SUFFIX,ads.example.net\nDOMAIN-KEYWORD,ad\nDOMAIN,bad.org,DIRECT"
        self.assertEqual(sync.parse(text, "a.list", "plugins/Block_Ads.lpx"),
                         {"DOMAIN,ads.example.org,REJECT", "DOMAIN-SUFFIX,ads.example.net,REJECT"})
        self.assertEqual(sync.parse(text, "h.list", "plugins/Block_HTTPDNS.lpx"),
                         {"DOMAIN,ads.example.org,REJECT"})


if __name__ == "__main__":
    unittest.main()
