"""
GameVault Local Server
Steam API proxy + static file server
Kullanım: python server.py
"""
import http.server
import urllib.request
import urllib.parse
import json
import os
import sys

PORT = 8642
DIR = os.path.dirname(os.path.abspath(__file__))

class GameVaultHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def do_GET(self):
        # Proxy: /api/search?q=QUERY → Steam Store Search
        if self.path.startswith('/api/search'):
            self.handle_steam_search()
        # Root → index.html
        elif self.path == '/':
            self.path = '/index.html'
            super().do_GET()
        else:
            super().do_GET()

    def handle_steam_search(self):
        try:
            parsed = urllib.parse.urlparse(self.path)
            params = urllib.parse.parse_qs(parsed.query)
            query = params.get('q', [''])[0]

            if not query:
                self.send_json({'items': []})
                return

            steam_url = f"https://store.steampowered.com/api/storesearch/?term={urllib.parse.quote(query)}&l=turkish&cc=TR"

            req = urllib.request.Request(steam_url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                self.send_json(data)

        except Exception as e:
            print(f"[HATA] Steam arama hatası: {e}")
            self.send_json({'items': [], 'error': str(e)}, status=500)

    def send_json(self, data, status=200):
        body = json.dumps(data).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', len(body))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)

    # Suppress log clutter
    def log_message(self, format, *args):
        if '/api/' in (args[0] if args else ''):
            print(f"  [Search] {args[0]}")


if __name__ == '__main__':
    print()
    print("  ========================================")
    print("       GameVault Server")
    print("  ========================================")
    print(f"  URL: http://localhost:{PORT}")
    print("  Kapatmak icin Ctrl+C")
    print("  ========================================")
    print()

    try:
        with http.server.HTTPServer(('', PORT), GameVaultHandler) as server:
            import webbrowser
            webbrowser.open(f'http://localhost:{PORT}')
            server.serve_forever()
    except KeyboardInterrupt:
        print("\n  GameVault kapatildi.")
        sys.exit(0)
