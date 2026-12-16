"""Build the static GitHub Pages demo into _site/: python demo/build.py."""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / '_site'
MARKER = '<script>\nconst $='


def build(site=SITE):
    if site.exists():
        shutil.rmtree(site)
    (site / 'demo').mkdir(parents=True)
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    if html.count(MARKER) != 1:
        raise SystemExit('index.html: main script not found')
    html = html.replace(MARKER, '<script src="demo/demo.js"></script>\n' + MARKER)
    html = html.replace('まずは下からWebサイトを登録してください。', 'キーワードを入力して検索してください（例: json dumps, git stash, 全文検索）。')
    (site / 'index.html').write_text(html, encoding='utf-8')
    for name in ('app.py', 'search_cache.py'):
        shutil.copy(ROOT / name, site / name)
    for name in ('bridge.py', 'demo.js', 'pages.json'):
        shutil.copy(ROOT / 'demo' / name, site / 'demo' / name)
    (site / '.nojekyll').touch()
    return site


if __name__ == '__main__':
    print(build())
