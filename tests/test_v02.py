import test_core
ROOT=test_core.ROOT
import unittest,json,sqlite3
from learner_model import initial,update
from adaptive_engine import plan
from knowledge_graph import Graph

class UpgradeTests(unittest.TestCase):
    setUp=test_core.CoreTests.setUp
    tearDown=test_core.CoreTests.tearDown
    evidence=test_core.CoreTests.evidence
    def test_duplicate_content(self):
        args=dict(question='  Q   one ',answer='A',feedback='first')
        self.s.record('a','la','arithmetic',1,evidence_id='e1',**args)
        before=self.s.states('a','la')
        result=self.s.record('a','la','arithmetic',0,evidence_id='e2',question='Q one',answer='A',feedback='changed rubric')
        self.assertTrue(result['duplicate']);self.assertEqual(before,self.s.states('a','la'))
    def test_id_conflict(self):
        self.s.record('a','la','arithmetic',1,evidence_id='id',question='q',feedback='ok')
        with self.assertRaisesRegex(ValueError,'conflict'): self.s.record('a','la','arithmetic',1,evidence_id='id',question='other',feedback='ok')
    def test_duplicate_after_restart(self):
        self.s.record('a','la','arithmetic',1,question='q',feedback='ok')
        self.s.close();from storage import Store;self.s=Store(self.path)
        self.assertTrue(self.s.record('a','la','arithmetic',1,question='q',feedback='ok')['duplicate'])
    def test_due_mastered(self):
        s=initial()
        for _ in range(8):s=update(s,1)
        s['due']='2000-01-01T00:00:00+00:00'
        result=plan(self.g,{'arithmetic':s},'arithmetic')
        self.assertFalse(result['complete']);self.assertEqual(result['steps'][0]['mode'],'到期复习')
        s['due']='2099-01-01T00:00:00+00:00';self.assertTrue(plan(self.g,{'arithmetic':s},'arithmetic')['complete'])
    def test_graph_bad_inputs(self):
        for value in [None,{}, {'title':'x','nodes':[]}, {'title':'x','nodes':[None]}]:
            with self.subTest(value=value),self.assertRaises(ValueError): Graph(value)
        for field,value in [('objectives','bad'),('minutes',True),('sources',[{'path':'a','kind':'book','page':0}]),('prerequisites',[{}]),('name',' ')]:
            data=json.loads(json.dumps(self.data));data['nodes'][0][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):Graph(data)
    def test_integrity(self):self.assertTrue(self.s.check()['ok'])
    def test_legacy_migration(self):
        self.evidence();self.s.db.execute('DROP TABLE evidence_keys');self.s.db.commit();self.s.close()
        from storage import Store
        self.s=Store(self.path);self.assertEqual(self.s.db.execute('SELECT count(*) FROM evidence_keys').fetchone()[0],1)
    def test_quantum_paths_and_sources(self):
        from demo import seed
        from document_parser import parse
        seed(self.s)
        a=self.s.snapshot('demo-qm-beginner','quantum-v1','stationary',90)
        b=self.s.snapshot('demo-qm-advanced','quantum-v1','stationary',90)
        self.assertNotEqual(a['plan']['steps'][0]['id'],b['plan']['steps'][0]['id'])
        self.assertEqual(b['plan']['steps'][0]['id'],'wavefunction')
        lines={c['line'] for c in parse(ROOT/'examples/quantum-mechanics/source.md')['chunks']}
        self.assertTrue(all(n['sources'][0]['line'] in lines for n in b['nodes']))
    def test_due_prerequisite_blocks_descendant(self):
        states={}
        for key in self.g.nodes:
            s=initial()
            for _ in range(8):s=update(s,1)
            s['due']='2000-01-01T00:00:00+00:00';states[key]=s
        steps=plan(self.g,states,'determinant',60)['steps']
        self.assertTrue(steps[0]['ready']);self.assertFalse(steps[1]['ready'])
    def test_concurrent_duplicate(self):
        from concurrent.futures import ThreadPoolExecutor
        from storage import Store
        def submit(_):
            s=Store(self.path)
            try:return s.record('parallel','la','arithmetic',1,question='same question',answer='same answer',feedback='ok')
            finally:s.close()
        with ThreadPoolExecutor(max_workers=2) as pool: results=list(pool.map(submit,range(2)))
        self.assertEqual(sum(bool(x.get('duplicate')) for x in results),1)
        self.assertEqual(self.s.states('parallel','la')['arithmetic']['attempts'],1)
    def test_integrity_mismatch(self):
        self.evidence();self.s.db.execute("UPDATE states SET data=json_set(data,'$.mastery',99)");self.s.db.commit()
        self.assertFalse(self.s.check()['ok'])
    def test_duplicate_scope_isolated(self):
        for learner in ('one','two'):self.s.record(learner,'la','arithmetic',1,question='Q',answer='A',feedback='OK',evidence_id='same')
        self.assertEqual(self.s.states('two','la')['arithmetic']['attempts'],1)
