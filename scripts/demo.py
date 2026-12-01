from pathlib import Path
import json

def seed(store):
    graph=json.loads((Path(__file__).resolve().parents[1]/'examples/linear-algebra/graph.json').read_text(encoding='utf-8'))
    store.put_graph('determinants',graph)
    # Synthetic evidence, explicitly isolated from real users; idempotent.
    for node in ('arithmetic','matrix'):
        for i in range(8):
            store.record('demo-advanced','determinants',node,1,question=f'Demo synthetic prerequisite evidence {i+1}',answer='synthetic correct',feedback='模拟正确回答，不代表真实教育效果',kind='calculation')
    store.record('demo-beginner','determinants','arithmetic',0,error='calculation',question='Demo: 2*3-4?',answer='0',feedback='模拟计算错误；正确值 2',kind='calculation')
    qm=json.loads((Path(__file__).resolve().parents[1]/'examples/quantum-mechanics/graph.json').read_text(encoding='utf-8'))
    store.put_graph('quantum-v1',qm)
    for node in ('complex','calculus','linear'):
        for i in range(8):
            store.record('demo-qm-advanced','quantum-v1',node,1,question=f'Demo {node} synthetic independent question {i+1}',answer='synthetic',feedback='模拟证据，不代表真人学习成效')
    store.record('demo-qm-beginner','quantum-v1','complex',0,question='Demo |1+i|²?',answer='2i',feedback='模拟概念误解：模平方为2',error='misconception')
    return {'demo':True,'seeded':True,'learners':['demo-beginner','demo-advanced']}
