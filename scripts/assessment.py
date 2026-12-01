"""Exact rational determinant validator; no eval or execution of student code."""
from fractions import Fraction

def determinant2(matrix,answer):
    if len(matrix)!=2 or any(len(r)!=2 for r in matrix): raise ValueError('Expected 2x2 matrix')
    a,b,c,d=(Fraction(str(x)) for r in matrix for x in r)
    expected=a*d-b*c
    return dict(correct=Fraction(answer)==expected,expected=str(expected),method='exact rational ad-bc')

def diagnostic(graph,states,target,limit=5):
    from learner_model import initial, mastered
    keys=[k for k in graph.order if k in graph.ancestors(target) and not mastered(states.get(k,initial()))]
    kinds=['concept','calculation','application','derivation','transfer']
    return [dict(node=k,kind=kinds[i%5],objective=graph.nodes[k]['objectives'],sources=graph.nodes[k]['sources']) for i,k in enumerate(keys[:limit])]
