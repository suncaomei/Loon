import unittest
from unittest.mock import patch

import sync
import upstream


class SyncTests(unittest.TestCase):
    def test_sources(self):
        urls = set(upstream.TARGETS) | set(upstream.MONITOR.values())
        self.assertTrue(all(upstream.allowed(url) for url in urls))
        self.assertFalse(upstream.allowed("https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/test"))
        self.assertFalse(upstream.allowed("https://kelee.one.example.org/test"))

    def test_personal_rules(self):
        sample = "DOMAIN,capcut.com\nDOMAIN,www.tiktok.com\nDOMAIN,new.example.org"
        with patch.dict(sync.SOURCES, {"rules/TikTok.lsr": [("test.lsr", 1)]}, clear=True), \
             patch.dict(sync.SETTINGS, {"max_drop_percent": 100}), patch("sync.check"):
            content = sync.generate(lambda url: sample)["rules/TikTok.lsr"]
        self.assertIn("DOMAIN-SUFFIX,tiktok.com", content)
        self.assertNotIn("DOMAIN,capcut.com", content)
        self.assertNotIn("DOMAIN,www.tiktok.com", content)
        self.assertIn("DOMAIN,new.example.org", content)

    def test_user_agent(self):
        with patch("upstream.urlopen", side_effect=TimeoutError) as request:
            for sources in sync.SOURCES.values():
                for url, _ in sources:
                    if url.split('/')[2] in upstream.KELEE:
                        with self.assertRaises(TimeoutError):
                            upstream.download(url)
                        self.assertEqual(request.call_args.args[0].get_header("User-agent"), upstream.SETTINGS['user_agent'])

    def test_invalid_response(self):
        with self.assertRaises(ValueError):
            sync.generate(lambda url: "<html>Access denied</html>")
        with self.assertRaises(ValueError):
            sync.generate(lambda url: "")

    def test_ad_filter(self):
        text = """[Rule]
DOMAIN, ads.example.org, REJECT
DOMAIN, ad.example.org, DIRECT
DOMAIN-SUFFIX, ads.example.net, REJECT
[Rewrite]
DOMAIN, ad.example.net, REJECT
[MitM]
hostname = *
"""
        self.assertEqual(sync.parse(text, "example.lpx", "plugins/Block_Ads.lpx"),
                         {"DOMAIN,ads.example.org,REJECT"})


if __name__ == "__main__":
    unittest.main()
