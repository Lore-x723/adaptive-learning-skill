import unittest,sys,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from knowledge_graph import Graph
from storage import Store
from learner_model import initial,update,mastered
from adaptive_engine import plan
from document_parser import parse
from assessment import determinant2
ROOT=Path(__file__).resolve().parents[1]

class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'state.db'; self.s=Store(self.path)
        self.data=json.loads((ROOT/'examples/linear-algebra/graph.json').read_text(encoding='utf-8')); self.s.put_graph('la',self.data); self.g=Graph(self.data)
    def tearDown(self): self.s.close(); self.tmp.cleanup()
    def evidence(self,node='arithmetic',score=1):
        return self.s.record('alice','la',node,score,question='test independent question '+str(sum(x['attempts'] for x in self.s.states('alice','la').values())),answer='test answer',feedback='test rubric')
    def test_different_paths(self):
        from demo import seed
        seed(self.s)
        a=self.s.snapshot('demo-beginner','determinants')['plan']['steps']
        b=self.s.snapshot('demo-advanced','determinants')['plan']['steps']
        self.assertEqual(a[0]['id'],'arithmetic'); self.assertEqual(b[0]['id'],'determinant')
    def test_prerequisites_first(self): self.assertEqual(plan(self.g,{},'determinant')['steps'][0]['id'],'arithmetic')
    def test_wrong_lowers_mastery(self):
        for _ in range(6): self.evidence()
        before=self.s.states('alice','la')['arithmetic']['mastery']; self.evidence(score=0)
        self.assertLess(self.s.states('alice','la')['arithmetic']['mastery'],before)
    def test_repeated_correct_unlocks(self):
        self.evidence(); self.assertFalse(mastered(self.s.states('alice','la')['arithmetic']))
        for _ in range(7): self.evidence()
        self.assertEqual(plan(self.g,self.s.states('alice','la'),'determinant')['steps'][0]['id'],'matrix')
    def test_restart(self):
        self.evidence(); before=self.s.snapshot('alice','la'); self.s.close(); self.s=Store(self.path)
        self.assertEqual(self.s.snapshot('alice','la')['events'],before['events'])
    def test_cycle(self):
        self.data['nodes'][0]['prerequisites']=['determinant']
        with self.assertRaisesRegex(ValueError,'Cycle'): Graph(self.data)
    def test_unknown(self):
        snap=self.s.snapshot('new','la'); self.assertTrue(all(n['state']['mastery'] is None for n in snap['nodes']))
    def test_review(self):
        self.evidence(); s=self.s.states('alice','la')['arithmetic']; self.assertEqual(s['interval'],1); self.assertIsNotNone(s['due'])
    def test_sources(self):
        parsed=parse(ROOT/'examples/linear-algebra/source.md')
        for n in self.g.nodes.values(): self.assertIn(n['sources'][0]['line'],[c['line'] for c in parsed['chunks']])
    def test_export_real_state(self):
        self.evidence(score=0); snapshot=self.s.snapshot('alice','la')
        self.assertEqual(snapshot['nodes'][0]['state']['mastery'],snapshot['events'][0]['after'])
        self.assertFalse(snapshot['demo'])
    def test_budget(self):
        self.assertEqual(plan(self.g,{},'determinant',1)['steps'],[])
        self.assertLessEqual(plan(self.g,{},'determinant',14)['used'],14)
    def test_invalid_evidence_atomic(self):
        with self.assertRaises(ValueError): self.evidence(score=float('nan'))
        self.assertEqual(self.s.states('alice','la'),{})
    def test_hints(self): self.assertLess(update(initial(),1,2)['mastery'],update(initial(),1,0)['mastery'])
    def test_exact_math(self): self.assertTrue(determinant2([[1,2],[3,4]],'-2')['correct'])

if __name__=='__main__': unittest.main(verbosity=2)
