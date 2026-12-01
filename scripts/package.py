"""Package the current Git commit under the canonical Skill directory."""
import hashlib
from pathlib import Path
import subprocess
from zipfile import ZipFile


def main():
    root = Path(__file__).resolve().parents[1]
    name = 'adaptive-learning-skill'
    output = root.parent / f'{name}-v0.2.zip'
    # Resolve HEAD: private or edited local files are outside this snapshot.
    subprocess.run(
        ['git', 'archive', '--format=zip', f'--prefix={name}/',
         f'--output={output}', 'HEAD'],
        cwd=root,
        check=True,
    )
    with ZipFile(output) as archive:
        if archive.testzip() is not None or f'{name}/SKILL.md' not in archive.namelist():
            raise ValueError('Archive integrity check failed')
    print(output)
    print('SHA256', hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
