"""No network or package installation; suitable for Windows preflight."""
import sys,shutil,sqlite3,tempfile,json,importlib.util
from pathlib import Path

def inspect():
    with tempfile.TemporaryDirectory(prefix='ALS-中文-') as d:
        p=Path(d)/'测试.sqlite3'; c=sqlite3.connect(p); c.execute('create table probe(x)'); c.close()
    return dict(python=sys.version,python_supported=sys.version_info>=(3,10),executable=sys.executable,sqlite=sqlite3.sqlite_version,unicode_path=True,codex=shutil.which('codex') or shutil.which('codex.cmd'),pypdf=bool(importlib.util.find_spec('pypdf')),platform=sys.platform)
if __name__=='__main__':
    result=inspect(); print(json.dumps(result,ensure_ascii=False,indent=2)); sys.exit(0 if result['python_supported'] else 1)
