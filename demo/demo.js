// GitHub Pages demo: answer the page's /api/* requests with app.py running in Pyodide.
(() => {
  const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
  const realFetch = window.fetch.bind(window);
  const banner = document.createElement('div');
  banner.id = 'demoBanner';
  banner.setAttribute('role', 'status');
  banner.style.cssText = 'background:#16795f;color:#fff;padding:10px 6%;font:14px system-ui,sans-serif;line-height:1.6';
  banner.textContent = 'デモ版を準備中…（ブラウザ内でPythonとSQLiteを読み込んでいます）';
  document.addEventListener('DOMContentLoaded', () => document.body.prepend(banner));

  const ready = (async () => {
    await new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = PYODIDE + 'pyodide.js';
      script.onload = resolve;
      script.onerror = () => reject(new Error('Pyodideを読み込めませんでした'));
      document.head.append(script);
    });
    const py = await loadPyodide({indexURL: PYODIDE});
    await py.loadPackage('sqlite3');
    const files = ['app.py', 'search_cache.py', 'demo/bridge.py', 'demo/pages.json'];
    const texts = await Promise.all(files.map(async file => {
      const response = await realFetch(file);
      if (!response.ok) throw new Error(file + 'を読み込めませんでした');
      return response.text();
    }));
    py.FS.mkdirTree('/home/pyodide');
    files.slice(0, 3).forEach((file, i) => py.FS.writeFile('/home/pyodide/' + file.split('/').pop(), texts[i]));
    const bridge = py.pyimport('bridge');
    bridge.setup(texts[3]);
    banner.innerHTML = 'デモ版: Little Search の <code>app.py</code> をブラウザ内（Pyodide + SQLite FTS5）で実行しています。'
      + 'サンプルの技術ドキュメントを検索できます。URL登録は <a style="color:#fff" href="https://github.com/rsasaki0109/search_engine#起動">ローカル版</a> でお試しください。';
    for (const query of ['json dumps', 'git stash', '全文検索']) {
      const link = document.createElement('a');
      link.href = '?q=' + encodeURIComponent(query);
      link.textContent = query;
      link.style.cssText = 'color:#fff;margin-left:10px;font-weight:600';
      banner.append(link);
    }
    return bridge;
  })();
  ready.catch(error => { banner.style.background = '#9d4039'; banner.textContent = 'デモ版を起動できませんでした: ' + error.message; });

  window.fetch = async (input, options = {}) => {
    const path = typeof input === 'string' ? input : '';
    if (!path.startsWith('/api/')) return realFetch(input, options);
    const bridge = await ready;
    const headers = new Headers(options.headers || {});
    const [status, body] = bridge.request(options.method || 'GET', path, options.body || '', headers.get('Content-Type') || '').toJs();
    return new Response(body, {status, headers: {'Content-Type': 'application/json; charset=utf-8'}});
  };
})();
