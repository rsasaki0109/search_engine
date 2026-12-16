import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'demo'))
import app  # noqa: E402
import bridge  # noqa: E402
import build  # noqa: E402


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original_db = app.DB
        self.addCleanup(setattr, app, 'DB', self.original_db)
        self.addCleanup(self.temp.cleanup)

    def setup_bridge(self):
        pages = (ROOT / 'demo' / 'pages.json').read_text(encoding='utf-8')
        bridge.setup(pages, Path(self.temp.name) / 'demo.db')

    def test_bridge_answers_api_requests(self):
        self.setup_bridge()
        status, body = bridge.request('GET', '/api/search?q=json%20dumps&page=1&site=')
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)['results'][0]['url'], 'https://docs.python.org/ja/3/library/json.html')
        status, body = bridge.request('POST', '/api/crawl', '{"url":"https://example.com"}', 'application/json')
        self.assertEqual(status, 403)
        self.assertIn('デモ版', json.loads(body)['error'])
        status, _ = bridge.request('POST', '/api/pages/delete', '{"url":"https://git-scm.com/docs/git-log"}', 'application/json')
        self.assertEqual(status, 200)

    def test_build_injects_demo_script(self):
        site = build.build(Path(self.temp.name) / 'site')
        html = (site / 'index.html').read_text(encoding='utf-8')
        self.assertEqual(html.count('demo/demo.js'), 1)
        for name in ('app.py', 'search_cache.py', 'demo/bridge.py', 'demo/demo.js', 'demo/pages.json', '.nojekyll'):
            self.assertTrue((site / name).exists(), name)


if __name__ == '__main__':
    unittest.main()
