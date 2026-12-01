"""Single stable CLI for Agent Skills and humans."""
import argparse,json,sys,os,sqlite3
from pathlib import Path
from storage import Store

def main():
    p=argparse.ArgumentParser(description='ALS deterministic learning backend')
    p.add_argument('--db',default=os.environ.get('ALS_DB',str(Path.home()/'.als'/'learning.sqlite3')))
    sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('import'); a.add_argument('course'); a.add_argument('file')
    a=sub.add_parser('parse'); a.add_argument('file')
    for cmd in ('plan','diagnose','export','record'):
        a=sub.add_parser(cmd); a.add_argument('learner'); a.add_argument('course')
        if cmd in ('plan','diagnose','export'): a.add_argument('--target'); a.add_argument('--minutes',type=int,default=60)
        if cmd=='record': a.add_argument('file',help='JSON assessment evidence')
    a=sub.add_parser('demo')
    sub.add_parser('check')
    args=p.parse_args()
    if args.command=='parse':
        from document_parser import parse
        result=parse(args.file)
    else:
        store=Store(args.db)
        try:
            if args.command=='import':
                store.put_graph(args.course,json.loads(Path(args.file).read_text(encoding='utf-8-sig'))); result={'imported':args.course}
            elif args.command=='record': result=store.record(args.learner,args.course,**json.loads(Path(args.file).read_text(encoding='utf-8-sig')))
            elif args.command=='check': result=store.check()
            elif args.command=='demo':
                from demo import seed
                result=seed(store)
            else:
                result=store.snapshot(args.learner,args.course,args.target,args.minutes)
                if args.command=='plan': result=result['plan']
                if args.command=='diagnose':
                    from assessment import diagnostic
                    result=diagnostic(store.graph(args.course),store.states(args.learner,args.course),result['plan']['target'])
        finally: store.close()
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if args.command=="check" and not result["ok"]: sys.exit(2)

if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,OSError,TypeError,sqlite3.Error) as e:
        print(json.dumps({'error':str(e)},ensure_ascii=False),file=sys.stderr); sys.exit(2)
