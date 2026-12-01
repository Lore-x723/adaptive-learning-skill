import unittest,sys,tempfile,threading,json
from pathlib import Path
from urllib.request import urlopen
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'dashboard'))
from server import handler
from storage import Store
from demo import seed
class DashboardTests(unittest.TestCase):
    def test_reads_live_database(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'live.db'; store=Store(path); seed(store)
            srv=ThreadingHTTPServer(('127.0.0.1',0),handler(path)); t=threading.Thread(target=srv.serve_forever,daemon=True); t.start()
            try:
                url=f'http://127.0.0.1:{srv.server_port}'
                with urlopen(url+'/') as response: self.assertIn('ALS',response.read().decode())
                def get():
                    with urlopen(url+'/api/state') as response: return json.load(response)
                before=len(get()['events'])
                store.record('demo-beginner','determinants','arithmetic',1,question='live update test',feedback='live evidence')
                self.assertEqual(len(get()['events']),before+1)
            finally: store.close(); srv.shutdown(); srv.server_close(); t.join()
    def test_goal_budget_and_bad_input(self):
        from urllib.error import HTTPError
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'test.db';store=Store(path);seed(store);store.close()
            srv=ThreadingHTTPServer(('127.0.0.1',0),handler(path));t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
            try:
                base=f'http://127.0.0.1:{srv.server_port}/api/state'
                with urlopen(base+'?target=arithmetic&minutes=5') as response:
                    plan=json.load(response)['plan'];self.assertEqual(plan['target'],'arithmetic');self.assertEqual(plan['budget'],5)
                for query in ('?minutes=bad','?minutes=-1','?target=missing'):
                    with self.subTest(query=query),self.assertRaises(HTTPError) as error:urlopen(base+query)
                    self.assertEqual(error.exception.code,400)
            finally:srv.shutdown();srv.server_close();t.join()
