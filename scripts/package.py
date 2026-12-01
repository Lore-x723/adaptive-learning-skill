"""Reproducible file selection; excludes private databases, caches and Git."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
root=Path(__file__).resolve().parents[1]
output=root.parent/'adaptive-learning-skill-v0.2.zip'
with ZipFile(output,'w',ZIP_DEFLATED) as archive:
    for p in sorted(root.rglob('*')):
        if not p.is_file() or any(x in p.relative_to(root).parts for x in ('.git','__pycache__','.venv')): continue
        if any(x in p.name for x in ('.sqlite3','.db','.env')) or p.suffix in ('.pyc','.zip'): continue
        archive.write(p,p.relative_to(root.parent))
with ZipFile(output) as archive:
    assert archive.testzip() is None
    assert root.name+'/SKILL.md' in archive.namelist()
print(output)
print('SHA256',hashlib.sha256(output.read_bytes()).hexdigest())
