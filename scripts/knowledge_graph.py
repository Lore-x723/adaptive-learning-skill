"""Validated prerequisite DAG; mastery belongs to learners, not shared nodes."""
import math, re, copy

def text(value): return isinstance(value,str) and bool(value.strip())

class Graph:
    def __init__(self, data):
        if not isinstance(data,dict) or not text(data.get('title')) or not isinstance(data.get('nodes'),list) or not 1 <= len(data['nodes']) <= 500:
            raise ValueError('Graph requires title and 1..500 nodes')
        data=copy.deepcopy(data)
        self.data = data
        self.nodes = {}
        for n in data['nodes']:
            if not isinstance(n,dict): raise ValueError('Node must be an object')
            key = n.get('id')
            if not isinstance(key, str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,80}',key) or key in self.nodes:
                raise ValueError('Invalid or duplicate node ID')
            for f in ('name', 'description', 'objectives', 'sources', 'prerequisites'):
                if f not in n: raise ValueError('Missing node field: ' + f)
            if not all(text(n[f]) for f in ('name','description')): raise ValueError('Empty node text')
            if not isinstance(n['objectives'],list) or not n['objectives'] or not all(text(x) for x in n['objectives']): raise ValueError('Invalid objectives')
            if not isinstance(n['sources'],list) or not n['sources']: raise ValueError('Invalid sources')
            for source in n['sources']:
                if not isinstance(source,dict) or not text(source.get('path')) or not text(source.get('kind')): raise ValueError('Invalid source')
                if source['kind'] != 'model-generated' and not any(k in source for k in ('line','page')): raise ValueError('Source location required')
                for loc in ('line','page'):
                    if loc in source and (type(source[loc]) is not int or source[loc]<1): raise ValueError('Invalid source location')
            if not isinstance(n['prerequisites'], list) or not all(text(x) for x in n['prerequisites']) or len(set(n['prerequisites'])) != len(n['prerequisites']):
                raise ValueError('Invalid prerequisites')
            for f in ('difficulty', 'importance'):
                if type(n.get(f)) not in (int,float) or not math.isfinite(n[f]) or not 1 <= n[f] <= 5:
                    raise ValueError('Invalid ' + f)
            if type(n.get('minutes')) is not int or not 1 <= n['minutes'] <= 1440: raise ValueError('Invalid minutes')
            if not n['sources']: raise ValueError('Source required (label generated content explicitly)')
            self.nodes[key] = n
        for n in self.nodes.values():
            if any(p not in self.nodes for p in n['prerequisites']): raise ValueError('Unknown prerequisite')
        self.order = self.topological()

    def topological(self):
        result, active, done = [], set(), set()
        def visit(k):
            if k in active: raise ValueError('Cycle detected at ' + k)
            if k in done: return
            active.add(k)
            for p in self.nodes[k]['prerequisites']: visit(p)
            active.remove(k); done.add(k); result.append(k)
        for k in sorted(self.nodes): visit(k)
        return result

    def ancestors(self, target):
        if target not in self.nodes: raise ValueError('Unknown target: ' + target)
        result = set()
        def visit(k):
            if k in result: return
            result.add(k)
            for p in self.nodes[k]['prerequisites']: visit(p)
        visit(target)
        return result

    def successors(self, key):
        return [k for k,n in self.nodes.items() if key in n['prerequisites']]
