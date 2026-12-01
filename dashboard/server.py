"""Read-only local dashboard; no external assets, no arbitrary file serving."""
import sys,json,argparse
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from storage import Store
PAGE=Path(__file__).with_name('index.html')

def handler(db):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url=urlparse(self.path)
            try:
                if url.path=='/': data=PAGE.read_bytes(); content='text/html; charset=utf-8'
                elif url.path=='/api/state':
                    q=parse_qs(url.query); s=Store(db)
                    try: payload=s.snapshot(q.get('learner',['demo-beginner'])[0],q.get('course',['determinants'])[0],q.get('target',[None])[0] or None,int(q.get('minutes',['60'])[0]))
                    finally: s.close()
                    data=json.dumps(payload,ensure_ascii=False).encode(); content='application/json; charset=utf-8'
                else: self.send_error(404); return
                self.send_response(200); self.send_header('Content-Type',content); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(data)
            except (ValueError,KeyError) as e:
                self.send_response(400); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(json.dumps({'error':str(e)}).encode())
    return Handler

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--db',required=True); p.add_argument('--port',type=int,default=3000); a=p.parse_args()
    # Refuse corrupt/inconsistent data before opening a local server.
    store=Store(a.db)
    try:
        report=store.check()
        if not report['ok']: raise SystemExit(str(report))
    finally: store.close()
    print(f'ALS dashboard: http://127.0.0.1:{a.port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',a.port),handler(a.db)).serve_forever()
