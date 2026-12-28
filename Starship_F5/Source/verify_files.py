"""Compare a complete, extracted delivery with its original file hashes.
Usage: python -B Source/verify_files.py
No external software or network service is contacted. Extract first.
"""
from pathlib import Path,PurePosixPath
import hashlib,re,sys

BASE=Path(__file__).resolve().parents[1]

def digest(file):
    h=hashlib.sha256()
    with file.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()

def verify():
    index=BASE/'SHA256SUMS.txt'
    if not index.exists():
        print('SHA256SUMS.txt is only included with the original complete delivery.')
        return 2
    items=0
    changed=0
    for line in index.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        expect,rel=line.split('  ',1)
        if not re.fullmatch(r'[a-f0-9]{64}',expect):raise ValueError('Invalid digest')
        name=PurePosixPath(rel)
        if name.is_absolute() or '..' in name.parts or ':' in rel or '\\' in rel:
            raise ValueError('Invalid path')
        path=BASE.joinpath(*name.parts)
        path.resolve().relative_to(BASE)
        items+=1
        if not path.is_file():
            changed+=1
            print('Missing:',name)
        elif digest(path)!=expect:
            changed+=1
            print('Changed:',name)
    print(items,'files checked,',changed,'missing or changed.')
    return int(changed>0 or items==0)
if __name__=='__main__':sys.exit(verify())

