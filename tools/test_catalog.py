"""Regression tests for the offline catalogue and resource changelog."""
from copy import deepcopy
import re
import unittest
from urllib.parse import parse_qs, urlsplit

import catalog


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.rules, cls.plugins = catalog.inventory()

    def test_same_size_replacement(self):
        first = catalog.history(catalog.HISTORY, None, self.data)
        self.assertEqual(first, catalog.history(first, self.data, self.data))
        next_data = deepcopy(self.data)
        next_data['files']['rules/AI.lsr'] = 'changed'
        second = catalog.history(first, self.data, next_data)
        self.assertIn('更新 rules/AI.lsr', second)
        self.assertEqual(second, catalog.history(second, next_data, next_data))
        with self.assertRaises(ValueError):
            catalog.history(first, next_data, next_data)

    def test_changes(self):
        old = deepcopy(self.data)
        old['counts']['active_rules'] -= 1
        old['files']['rules/Old.lsr'] = 'old'
        del old['files']['plugins/QuickSearch.lpx']
        old['sources'][next(iter(old['sources']))] = 'previous'
        update = catalog.history(catalog.HISTORY, old, self.data)
        for text in ('启用规则', '移除 rules/Old.lsr', '新增 plugins/QuickSearch.lpx', '上游文件'):
            self.assertIn(text, update)

    def test_import_targets(self):
        doc = catalog.read('README.md')
        links = re.findall(r'\]\((https://www.nsloon.com/openloon/import\?[^)]+)\)', doc)
        self.assertEqual(len(links), 2 + len(self.rules) + len(self.plugins))
        self.assertEqual(len(set(links)), len(links))
        for link in links:
            (kind, (url,)), = parse_qs(urlsplit(link).query).items()
            if url.startswith(catalog.BASE):
                path = catalog.ROOT / url[len(catalog.BASE):]
                self.assertTrue(path.is_file(), url)
                self.assertEqual(kind, {'.lcf':'sub','.json':'iconset','.lpx':'plugin','.lsr':'rules'}[path.suffix])
            else:
                self.assertEqual(kind, 'plugin')
                self.assertTrue(url.endswith('/Sub-Store/master/config/Loon.plugin'))

    def test_local_document_links(self):
        for page in [catalog.ROOT/'README.md', catalog.ROOT/'CHANGELOG.md',
                     *catalog.ROOT.glob('Docs/*.md'), *catalog.ROOT.glob('examples/*.md')]:
            for ref in re.findall(r'\]\((?!https?://|#)([^)]+)\)', page.read_text(encoding='utf8')):
                self.assertTrue((page.parent/ref.split('#')[0]).exists(), (page.name, ref))


if __name__ == '__main__':
    unittest.main()
