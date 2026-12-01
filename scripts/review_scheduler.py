"""Simplified SM-2 inspired scheduler, NOT FSRS or full SM-2."""
from datetime import datetime, timedelta

def schedule(s, score, hints=0):
    s = dict(s)
    quality = round(5*score/(1+.35*hints))
    if quality < 3:
        s['streak'], s['interval'] = 0, 1
    else:
        s['streak'] += 1
        s['interval'] = 1 if s['streak']==1 else 3 if s['streak']==2 else max(1,round(s['interval']*s['ease']))
    s['ease'] = max(1.3,s['ease']+.1-(5-quality)*(.08+(5-quality)*.02))
    s['due'] = (datetime.fromisoformat(s['last_studied'])+timedelta(days=s['interval'])).isoformat()
    return s
