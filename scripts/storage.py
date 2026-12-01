"""SQLite transactions make assessment event and state atomic."""
import sqlite3, json, hashlib, unicodedata
from datetime import datetime
from pathlib import Path
from learner_model import initial, update, now
from review_scheduler import schedule

class Store:
    def __init__(self,path):
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        self.db = sqlite3.connect(str(path))
        self.db.executescript('''CREATE TABLE IF NOT EXISTS graphs(id TEXT PRIMARY KEY, data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS learners(id TEXT PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS states(learner TEXT, course TEXT, node TEXT, data TEXT, PRIMARY KEY(learner,course,node));
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, learner TEXT, course TEXT, node TEXT, data TEXT);''')
        self.db.execute("CREATE TABLE IF NOT EXISTS evidence_keys(learner TEXT,course TEXT,node TEXT,evidence_id TEXT,fingerprint TEXT,event_id INTEGER, UNIQUE(learner,course,evidence_id), UNIQUE(learner,course,node,fingerprint))")
        # Backfill v0.1 without rewriting historic states or deleting evidence.
        with self.db:
            for event_id,learner,course,node,raw in self.db.execute('SELECT id,learner,course,node,data FROM events').fetchall():
                event=json.loads(raw)
                fp=self.fingerprint(event.get('question',''),event.get('answer',''))
                self.db.execute('INSERT OR IGNORE INTO evidence_keys VALUES(?,?,?,?,?,?)',(learner,course,node,event.get('evidence_id',f'legacy-{event_id}'),fp,event_id))
        self.db.execute('PRAGMA user_version=2')
    @staticmethod
    def fingerprint(question,answer):
        def normalize(x): return ' '.join(unicodedata.normalize('NFKC',x).split())
        return hashlib.sha256(json.dumps([normalize(question),normalize(answer)],ensure_ascii=False).encode()).hexdigest()
    def close(self): self.db.close()
    def put_graph(self,key,graph):
        from knowledge_graph import Graph
        Graph(graph)
        if not isinstance(key,str) or not key.strip(): raise ValueError('Course ID required')
        with self.db:
            old=self.db.execute('SELECT data FROM graphs WHERE id=?',(key,)).fetchone()
            if old and json.loads(old[0]) != graph: raise ValueError('Course exists; use a new version ID')
            self.db.execute('INSERT OR IGNORE INTO graphs VALUES(?,?)',(key,json.dumps(graph,ensure_ascii=False)))
    def graph(self,key):
        from knowledge_graph import Graph
        row=self.db.execute('SELECT data FROM graphs WHERE id=?',(key,)).fetchone()
        if not row: raise ValueError('Unknown course')
        return Graph(json.loads(row[0]))
    def states(self,learner,course):
        return {k:json.loads(d) for k,d in self.db.execute('SELECT node,data FROM states WHERE learner=? AND course=?',(learner,course))}
    def record(self,learner,course,node,score,hints=0,error=None,question='',answer='',feedback='',kind='concept',minutes=0,evidence_id=None):
        graph=self.graph(course)
        if node not in graph.nodes: raise ValueError('Unknown node')
        if not all(isinstance(x,str) for x in (learner,question,answer,feedback)) or not learner.strip() or not question.strip() or not feedback.strip(): raise ValueError('Learner, question and feedback required')
        if kind not in ('concept','calculation','application','derivation','transfer'): raise ValueError('Invalid assessment kind')
        if type(minutes) is not int or not 0 <= minutes <= 1440: raise ValueError('Invalid study minutes')
        if evidence_id is not None and (not isinstance(evidence_id,str) or not evidence_id.strip() or len(evidence_id)>200): raise ValueError('Invalid evidence ID')
        fp=self.fingerprint(question,answer)
        evidence_id=evidence_id or 'sha256-'+hashlib.sha256((node+fp).encode()).hexdigest()
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            oldkey=self.db.execute('SELECT node,fingerprint,event_id FROM evidence_keys WHERE learner=? AND course=? AND evidence_id=?',(learner,course,evidence_id)).fetchone()
            if oldkey and (oldkey[0]!=node or oldkey[1]!=fp): raise ValueError('Evidence ID conflict')
            duplicate=oldkey or self.db.execute('SELECT node,fingerprint,event_id FROM evidence_keys WHERE learner=? AND course=? AND node=? AND fingerprint=?',(learner,course,node,fp)).fetchone()
            if duplicate:
                event=json.loads(self.db.execute('SELECT data FROM events WHERE id=?',(duplicate[2],)).fetchone()[0])
                return dict(event,duplicate=True)
            self.db.execute('INSERT OR IGNORE INTO learners VALUES(?)',(learner,))
            old=self.states(learner,course).get(node,initial())
            new=schedule(update(old,score,hints,error),score,hints)
            event=dict(evidence_id=evidence_id,fingerprint=fp,timestamp=now(),score=score,hints=hints,error=error,question=question,answer=answer,
                       feedback=feedback,kind=kind,minutes=minutes,before=old['mastery'],after=new['mastery'])
            self.db.execute('INSERT OR REPLACE INTO states VALUES(?,?,?,?)',(learner,course,node,json.dumps(new)))
            cursor=self.db.execute('INSERT INTO events(learner,course,node,data) VALUES(?,?,?,?)',(learner,course,node,json.dumps(event,ensure_ascii=False)))
            self.db.execute('INSERT INTO evidence_keys VALUES(?,?,?,?,?,?)',(learner,course,node,evidence_id,fp,cursor.lastrowid))
        return event
    def check(self):
        issues=[]; warnings=[]
        if self.db.execute('PRAGMA integrity_check').fetchone()[0]!='ok': issues.append('SQLite integrity failure')
        graphs={}
        for course,raw in self.db.execute('SELECT id,data FROM graphs'):
            try: graphs[course]=self.graph(course)
            except (ValueError,KeyError,TypeError) as e: issues.append(str(e))
        latest={}; counts={}; fingerprints=set()
        for event_id,learner,course,node,raw in self.db.execute('SELECT id,learner,course,node,data FROM events ORDER BY id'):
            try:
                if course not in graphs or node not in graphs[course].nodes: raise ValueError('Orphan event')
                event=json.loads(raw);key=(learner,course,node)
                if type(event['score']) not in (int,float) or not 0<=event['score']<=1: raise ValueError('Invalid event score')
                fingerprint=key+(self.fingerprint(event['question'],event['answer']),)
                if fingerprint in fingerprints: warnings.append(f'Historical duplicate event {event_id}; state retained, not recalculated')
                fingerprints.add(fingerprint);latest[key]=event['after'];counts[key]=counts.get(key,0)+1
            except (ValueError,KeyError,TypeError) as e: issues.append(str(e))
        seen=set()
        for learner,course,node,raw in self.db.execute('SELECT learner,course,node,data FROM states'):
            try:
                key=(learner,course,node);seen.add(key)
                if course not in graphs or node not in graphs[course].nodes: raise ValueError('Orphan state')
                s=json.loads(raw)
                if s['mastery'] is not None and not 0<=s['mastery']<=100: raise ValueError('Invalid mastery')
                if not 0<=s['confidence']<=1: raise ValueError('Invalid confidence')
                for field in ('attempts','streak','interval'):
                    if type(s[field]) is not int or s[field]<0: raise ValueError('Invalid '+field)
                for field in ('due','last_studied'):
                    if s[field] is not None and datetime.fromisoformat(s[field]).tzinfo is None: raise ValueError('Timestamp requires timezone')
                if key not in latest or latest[key]!=s['mastery'] or counts[key]!=s['attempts']: raise ValueError('Event/state mismatch')
            except (ValueError,KeyError,TypeError) as e: issues.append(str(e))
        if set(latest)-seen: issues.append('Events missing materialized states')
        return dict(ok=not issues,issues=issues,warnings=warnings,schema_version=2)
    def snapshot(self,learner,course,target=None,minutes=60):
        from adaptive_engine import plan
        from learner_model import category
        g=self.graph(course); states=self.states(learner,course)
        events=[dict(node=k,**json.loads(d)) for k,d in self.db.execute('SELECT node,data FROM events WHERE learner=? AND course=? ORDER BY id',(learner,course))]
        nodes=[dict(n,successors=g.successors(k),state=states.get(k,initial()),status=category(states.get(k,initial()))) for k,n in g.nodes.items()]
        return dict(learner=learner,course=course,demo=learner.startswith('demo-'),nodes=nodes,events=events,
                    plan=plan(g,states,target or g.order[-1],minutes),generated_at=now())
