from datetime import datetime
from learner_model import initial, mastered, category, now

def plan(graph, states, target, minutes=30, timestamp=None):
    if type(minutes) is not int or not 1 <= minutes <= 1440: raise ValueError('Minutes must be positive')
    timestamp = timestamp or now()
    relevant = graph.ancestors(target)
    def overdue(k):
        s=states.get(k,initial())
        return bool(s['due'] and datetime.fromisoformat(s['due']) <= datetime.fromisoformat(timestamp))
    pending = {k for k in relevant if not mastered(states.get(k,initial())) or overdue(k)}
    required=set(pending)
    ordered, result, used = [], [], 0
    def priority(k):
        s, n = states.get(k,initial()), graph.nodes[k]
        due = bool(s['due'] and datetime.fromisoformat(s['due']) <= datetime.fromisoformat(timestamp))
        return (-(n['importance']*10 + 20*due + 15*bool(s['last_error']) + (100-(s['mastery'] or 0))/10 - n['difficulty']), k)
    while pending:
        ready = [k for k in pending if not any(p in pending for p in graph.nodes[k]['prerequisites'])]
        k = min(ready,key=priority)
        ordered.append(k); pending.remove(k)
    for k in ordered:
        n,s = graph.nodes[k],states.get(k,initial())
        if used+n['minutes'] > minutes: break  # never jump over an unplanned prerequisite
        blocked = [p for p in n['prerequisites'] if p in required]
        mode = '到期复习' if overdue(k) else '错误纠正' if s['last_error'] else '前置诊断' if s['mastery'] is None else '例题演示' if (s['mastery'] or 0)<60 else '快速复习'
        result.append(dict(id=k,name=n['name'],minutes=n['minutes'],mode=mode,review=overdue(k),
                           ready=not blocked,blocked_by=blocked,
                           reason=f"{category(s)}；重要性 {n['importance']}/5；" + ('需先通过前置测评' if blocked else '当前可执行')))
        used += n['minutes']
    return dict(target=target,budget=minutes,used=used,steps=result,
                complete=not ordered,remaining=ordered[len(result):],
                note='后续节点仅为条件计划；每次测评后重新规划。预算不足时增加时间或拆分节点。')
