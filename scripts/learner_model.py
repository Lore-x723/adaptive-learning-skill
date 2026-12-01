"""Transparent bounded evidence model, not a calibrated knowledge tracer."""
from datetime import datetime, timezone
import math

def now(): return datetime.now(timezone.utc).isoformat()

def initial():
    return dict(mastery=None, confidence=0.0, evidence=0.0, attempts=0, last_studied=None,
                last_error=None, streak=0, interval=0, ease=2.5, due=None)

def mastered(s):
    return s['mastery'] is not None and s['mastery'] >= 75 and s['confidence'] >= .6

def category(s):
    if s['mastery'] is None: return '未评估'
    if s['last_error'] == 'misconception': return '概念误解'
    if s['mastery'] < 25: return '完全不了解'
    if s['last_error'] == 'application': return '理解但应用困难'
    if mastered(s): return '熟练掌握' if s['mastery'] >= 90 else '基本掌握'
    return '需要更多证据或练习'

def update(s, score, hints=0, error=None, timestamp=None):
    if type(score) not in (int,float) or not math.isfinite(score) or not 0 <= score <= 1:
        raise ValueError('Score must be finite and between 0 and 1')
    if type(hints) is not int or not 0 <= hints <= 10: raise ValueError('Invalid hints')
    if error not in (None,'misconception','calculation','application','derivation','transfer','unknown'):
        raise ValueError('Invalid error type')
    out = dict(s)
    effective = score / (1 + .35*hints)
    prior = 35 if s['mastery'] is None else s['mastery']
    out['mastery'] = round(max(0,min(100, prior + .35*(100*effective-prior))),2)
    out['evidence'] += 1/(1+hints)
    out['confidence'] = round(1-math.exp(-out['evidence']/4),4)
    out['attempts'] += 1
    out['last_error'] = error if score < 1 else None
    out['last_studied'] = timestamp or now()
    return out
