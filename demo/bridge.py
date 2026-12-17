"""Run app.Handler inside Pyodide: the GitHub Pages demo calls it instead of an HTTP server."""
import io
import json
from email.message import Message

import app

DEMO_MESSAGE = 'デモ版ではURLの登録・更新はできません。ローカルで python app.py を起動すると、任意のサイトを登録できます。'
CRAWL_PATHS = ('/api/crawl', '/api/sites/refresh', '/api/sites/retry')


class DemoServer:
    search_cache = None


class DemoHandler(app.Handler):
    def __init__(self, method, path, body, content_type):
        self.command, self.path = method, path
        self.request_version = 'HTTP/1.1'
        self.requestline = f'{method} {path} HTTP/1.1'
        self.client_address = ('demo', 0)
        self.server = DemoServer()
        self.close_connection = True
        self.headers = Message()
        if content_type:
            self.headers['Content-Type'] = content_type
        self.headers['Content-Length'] = str(len(body))
        self.rfile, self.wfile = io.BytesIO(body), io.BytesIO()

    def log_message(self, *args):
        pass

    def do_POST(self):
        # Browsers cannot crawl other sites (CORS, robots.txt), so the demo index is read-only apart from deletion.
        if self.path in CRAWL_PATHS:
            return self.reply({'error': DEMO_MESSAGE}, 403)
        return super().do_POST()


def setup(pages_json, db='/tmp/demo.db'):
    app.DB = app.Path(db)
    app.state['message'] = 'デモ版: サンプルページを検索できます（URL登録はローカル版のみ）'
    app.init_db()
    for page in json.loads(pages_json):
        app.save_page(page['url'], page['title'], page['body'])


def request(method, path, body='', content_type=''):
    handler = DemoHandler(method, path, body.encode(), content_type)
    handler.do_GET() if method == 'GET' else handler.do_POST()
    head, _, payload = handler.wfile.getvalue().partition(b'\r\n\r\n')
    status = int(head.split(b' ', 2)[1])
    return status, payload.decode()
