#!/usr/bin/env python3
"""在新目录恢复所选作品。Python 3.11+。只访问本作品已固定版本的 GitHub 发行附件。
可用 --list 查看分组，--group all 还原本版全部非重复成果，--offline 使用已有下载。"""
from pathlib import Path, PurePosixPath
import argparse, hashlib, http.client, json, os, re, shutil, stat, sys, tempfile, time
import urllib.error, urllib.parse, urllib.request, zipfile

ARCHIVE = json.loads(r'''{
  "repo": "Starship-F5",
  "version": "v2.0.0",
  "folder": "Starship-F5-Studio",
  "items": [
    {
      "name": "Assembly_3D.html",
      "size": 43357287,
      "sha": "dff40b931e65b7d9789e05f39fd1db919922a736741cbf390c8a7e58dcf07287",
      "groups": [],
      "target": null
    },
    {
      "name": "Assembly_Preview.mp4",
      "size": 218967907,
      "sha": "438d5b0743075bb6f1ab614edc224551ebf92902b6853ba43b96cb4c5aec9958",
      "groups": [
        "shorts",
        "all"
      ],
      "target": "Extras/Preview/Assembly_Preview.mp4"
    },
    {
      "name": "B12_Return.mp4",
      "size": 24588898,
      "sha": "d877cdd4b1938f08ccbe0abd941008423255d99cd28cb1cc4a14f2771c334ca7",
      "groups": [
        "shorts",
        "all"
      ],
      "target": "Starship_F5/Starbase/B12_Return.mp4"
    },
    {
      "name": "Flight_Preview.mp4",
      "size": 153706818,
      "sha": "85c78f7aa2638b0dea81aaec574dd8461bd5ccfd5048546dbafa72b71b0e1b95",
      "groups": [
        "shorts",
        "all"
      ],
      "target": "Extras/Preview/Flight_Preview.mp4"
    },
    {
      "name": "Gallery-Flight.zip",
      "size": 130516720,
      "sha": "a4f3f5fbd8585d5e382b7736b775fc66b30ac26d5a343b7a7f4508c06acee5ac",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Gallery-Orthographic.zip",
      "size": 44547818,
      "sha": "9d807e6dc05f848f092e1c8fc06523f52f989fa9d6d6890a0ffb0d6af32c980c",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Gallery-Parts-and-Print.zip",
      "size": 162213123,
      "sha": "2663018a9a2dcdd2766e599c262378c0c5d4c5dcc607738da34838c7b6f03c85",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Gallery-Recovery.zip",
      "size": 139089669,
      "sha": "1d0071991bcbf0b5b413a8d3552a89c8cc0d0caf943d1e9db14255e445fcf6c9",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Gallery-Stack-01-16.zip",
      "size": 209445613,
      "sha": "cdfaf38acd5e352aa87821b05807c11800ab2d301e44fecc5e44adf0804c9b18",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Gallery-Stack-17-32.zip",
      "size": 199484068,
      "sha": "e8a557cf0d9da40d20b9f7b548b64a4d9bfa5f22ca5420fc2a24027d978be32a",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Gallery-Stack-33-48.zip",
      "size": 203952282,
      "sha": "5ae4640e038b806ed9ede5cb2730dff51b21d432e76541c2f51c4446145b7cb7",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Gallery-Tower-Day.zip",
      "size": 176043898,
      "sha": "e65294c3fb46eceb9babb50eefc3455dfd50227fde2ef1fc1418bd32df70cbae",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Gallery-Tower-Return.zip",
      "size": 166994193,
      "sha": "6dd9d6c19f0ba9019983724d2d341202525f9ae2e9ef480f0c42c31c0dd226fb",
      "groups": [
        "gallery",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Models-Components.zip",
      "size": 116212555,
      "sha": "eee76f67d70b0fad96ce007d85f2e198f8952a4fabc2808ce51cf63521d6c704",
      "groups": [
        "model",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Offline-Viewers.zip",
      "size": 195613845,
      "sha": "0f5b94070c2638babbf96bd1d72101275ef9e3c81d77d9ef9e01974b64b30745",
      "groups": [
        "model",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Parts_3D.html",
      "size": 18001011,
      "sha": "139c79591c374975da95799c8b75a9a02b1f75ad6319754ad6e13dc2338bba5e",
      "groups": [],
      "target": null
    },
    {
      "name": "Showcase-Audio.zip",
      "size": 53094274,
      "sha": "a65c0efcbd9885dc6a779f713f7c9cf3b3ac600ab6791b84f7495f2c3703b6e8",
      "groups": [],
      "target": null
    },
    {
      "name": "Starbase_3D.html",
      "size": 46426920,
      "sha": "7e82d66b30a686ef6d0066b81219a2655ed67ecbd80167733799af57dfbef36b",
      "groups": [],
      "target": null
    },
    {
      "name": "Starship-F5-Edit.zip",
      "size": 575566395,
      "sha": "ebfc521e3593fa9c17f6cf4a822064155ebe70cd6dc1c6dba37eb75204a86d9c",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Starship-F5-Project.zip",
      "size": 246494881,
      "sha": "de0ecbe1d98a190aa8200cecbefd340b45d1c2a7cba6435397608bb7228c7105",
      "groups": [
        "model",
        "edit",
        "source",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Starship-F5-Web.zip",
      "size": 705197062,
      "sha": "2f311718b74894c6f70732ecdfc8f36b40815d208375704cb2a11b9908810c02",
      "groups": [
        "web",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Starship-Tracking.zip",
      "size": 257192,
      "sha": "f1fb03ebbfe5bfcf4ca63184d3c3d30f212a8f1ee0f5c91c5e470786d98ffdf3",
      "groups": [
        "edit",
        "all"
      ],
      "target": "zip"
    },
    {
      "name": "Starship.zh-CN.srt",
      "size": 2949,
      "sha": "47423316d5355eed1d8a4e7b159bb3e034efb6c6b7bc4cc0cbbcc7acc750fbe6",
      "groups": [
        "film"
      ],
      "target": "Starship_F5/Subtitles/Starship.zh-CN.srt"
    },
    {
      "name": "Starship.zh-CN.vtt",
      "size": 2957,
      "sha": "aec044c6681a22ec6350401398d1b3bc04c93c2823ace66572f84b682f9ce5fd",
      "groups": [
        "film"
      ],
      "target": "Starship_F5/Subtitles/Starship.zh-CN.vtt"
    },
    {
      "name": "Starship_3D.html",
      "size": 92213615,
      "sha": "6a360333014670e109280582faf950207efbb85922bfda24dc78b19d96259f07",
      "groups": [],
      "target": null
    },
    {
      "name": "Starship_F5.glb",
      "size": 59849976,
      "sha": "42d640cff28dce96ac35315e9510ab11b8bf15336e6d208c0ab8e096350d9724",
      "groups": [
        "model",
        "all"
      ],
      "target": "Starship_F5/Starship_F5.glb"
    },
    {
      "name": "Starship_F5.mp4",
      "size": 272931547,
      "sha": "630955ae775f5ab7c1565f496c1e308432952bf11ca9d9cf3614050bb1e02b7b",
      "groups": [
        "shorts",
        "all"
      ],
      "target": "Starship_F5/Starship_F5.mp4"
    },
    {
      "name": "Starship_F5_Atlas.pdf",
      "size": 51479434,
      "sha": "49f8a6a17ac6231f33e0a3eb7b82ddf57eeb750611a583e635884ae912a0f069",
      "groups": [
        "model",
        "all"
      ],
      "target": "Starship_F5/output/pdf/Starship_F5_Atlas.pdf"
    },
    {
      "name": "Starship_F5_HD.glb",
      "size": 377893404,
      "sha": "aa56e6d68ec2eafc69cc5041dcf966d413c0dab67ef563a8011d00c236c934bb",
      "groups": [
        "model",
        "all"
      ],
      "target": "Starship_F5/Starship_F5_HD.glb"
    },
    {
      "name": "Starship_Sections.html",
      "size": 55691655,
      "sha": "5362919868eb7ebd6cd46ada771c1053ae8f57064d18d758a9b0e9580169dff5",
      "groups": [],
      "target": null
    },
    {
      "name": "Starship_Showcase.mp4",
      "size": 527150352,
      "sha": "717c8f9b46390524861070741407a7e890d9b9b1d22189f65b3acca3568d1c9a",
      "groups": [
        "film",
        "all"
      ],
      "target": "Starship_F5/Starship_Showcase.mp4"
    }
  ]
}''')
FILES = {r['name']: r for r in ARCHIVE['items']}
BASE = 'https://github.com/helloZ10001/{repo}/releases/download/{version}/'.format(**ARCHIVE)
CHUNK = 1024 * 1024

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def valid(path, size, sha):
    return path.is_file() and path.stat().st_size == size and digest(path) == sha

def safe_path(root, key):
    pp = PurePosixPath(key)
    if not key or str(pp) != key or pp.is_absolute() or '..' in pp.parts or '\\' in key or ':' in key:
        raise ValueError('无效文件名 ' + key)
    q = root
    for name in pp.parts:
        if name in ('.', '..') or name.endswith(('.', ' ')) or '\0' in name:
            raise ValueError(key)
        q = q / name
        if q.is_symlink():
            raise ValueError('跳过符号链接 ' + key)
        if q.exists() and getattr(q.lstat(), 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 1024):
            raise ValueError('跳过重解析点 ' + key)
    if not q.resolve().is_relative_to(root):
        raise ValueError(key)
    return q

class AssetOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, target):
        u = urllib.parse.urlsplit(target)
        host = u.hostname or ''
        if (u.scheme != 'https' or u.username or u.password or u.port not in (None,443)
                or not (host == 'github.com' or host.endswith('.githubusercontent.com'))):
            raise ValueError('发行附件跳转到未知来源，已停止')
        return super().redirect_request(req, fp, code, msg, headers, target)

def fetch(item, cache, offline):
    name, size, sha = item['name'], item['size'], item['sha']
    q = safe_path(cache, name)
    if q.exists():
        if not valid(q, size, sha):
            raise ValueError('同名文件校验失败，保留原文件，请移出后重试 ' + str(q))
        return q
    if offline:
        raise FileNotFoundError(str(q))
    cache.mkdir(parents=True, exist_ok=True)
    part = safe_path(cache, name + '.part')
    url = BASE + urllib.parse.quote(name, safe='')
    opener = urllib.request.build_opener(AssetOnly)
    for attempt in range(7):
        start = part.stat().st_size if part.exists() else 0
        if start > size:
            raise ValueError('临时文件超过预期大小 ' + str(part))
        if start == size:
            break
        headers = {'User-Agent':'Exhibition-Archive/1', 'Accept-Encoding':'identity'}
        if start:
            headers['Range'] = f'bytes={start}-'
        try:
            req = urllib.request.Request(url, headers=headers)
            with opener.open(req, timeout=75) as r:
                if r.status == 206:
                    match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', r.headers.get('Content-Range',''))
                    if not match or int(match[1]) != start or int(match[3]) != size:
                        raise ValueError('远端分段范围错误')
                elif r.status == 200:
                    start = 0
                else:
                    raise ValueError('下载状态异常 ' + str(r.status))
                with part.open('ab' if start else 'wb') as w:
                    now, mark = start, start
                    while block := r.read(CHUNK):
                        now += len(block)
                        if now > size:
                            raise ValueError('远端文件大小超出清单')
                        w.write(block)
                        if now - mark >= 32 * CHUNK:
                            print(f'  {now/size:.0%}', flush=True)
                            mark = now
            if part.stat().st_size == size:
                break
        except (OSError, http.client.HTTPException) as exc:
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (401, 403, 404):
                raise RuntimeError(f'{name} HTTP {exc.code}') from None
            if attempt == 6:
                raise RuntimeError('网络或文件写入中断，可重试 ' + name) from None
            print(f'  重试 {attempt+1}', flush=True)
        time.sleep(min(20, 2 ** attempt))
    if not valid(part, size, sha):
        raise ValueError('文件校验失败，请检查临时下载 ' + str(part))
    if q.exists():
        raise FileExistsError(str(q))
    part.replace(q)
    return q

def place(reader, out, expected=None):
    """先在目标同级目录写入临时文件，再原子移入。已修改的文件保持原样。"""
    out.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    exists = out.exists()
    temp = None
    try:
        if not exists:
            temp = tempfile.NamedTemporaryFile(dir=out.parent, prefix='.restore-', delete=False)
        for stream in reader:
            with stream:
                while block := stream.read(CHUNK):
                    h.update(block)
                    if temp:
                        temp.write(block)
        value = h.hexdigest()
        if expected and value != expected:
            raise ValueError('合并校验失败 ' + out.name)
        if exists:
            if not out.is_file() or digest(out) != value:
                raise FileExistsError('保留已有修改，请选择新目录 ' + str(out))
        else:
            temp.close()
            if out.exists():
                raise FileExistsError(str(out))
            Path(temp.name).replace(out)
    finally:
        if temp:
            temp.close()
            Path(temp.name).unlink(missing_ok=True)

def unpack(q, root):
    with zipfile.ZipFile(q) as z:
        names=set()
        for info in z.infolist():
            if info.is_dir():
                continue
            mode = stat.S_IFMT(info.external_attr >> 16)
            key = info.filename
            if mode not in (0, stat.S_IFREG) or key.casefold() in names:
                raise ValueError('无效归档成员 ' + key)
            names.add(key.casefold())
            out = safe_path(root, key)
            place([z.open(info)], out)

def main():
    if hasattr(sys.stdout,'reconfigure'):
        sys.stdout.reconfigure(errors='replace')
    ap=argparse.ArgumentParser(description=__doc__)
    groups=sorted(set(g for r in FILES.values() for g in r['groups']))
    ap.add_argument('--list', action='store_true', help='列出分组和所需下载量')
    ap.add_argument('--group', choices=groups, action='append', help='可多次选择，自动去重')
    ap.add_argument('--asset', action='append', choices=sorted(FILES), metavar='NAME', help='按附件名下载到缓存，不展开')
    ap.add_argument('--dest', type=Path, default=Path(ARCHIVE['folder']), help='解压目录，推荐空目录')
    ap.add_argument('--cache', type=Path, help='发行附件目录，默认放在解压目录下的 Downloads 中')
    ap.add_argument('--offline', action='store_true', help='只使用缓存中的文件')
    ap.add_argument('--verify', action='store_true', help='仅验证缓存的文件大小和 SHA-256，无网络请求')
    ap.add_argument('--no-extract', action='store_true', help='仅下载并校验')
    if 'join' in ARCHIVE:
        ap.add_argument('--join', action='store_true', help='离线校验并合并现有的六个母版文件，配合 --cache 使用')
    if ARCHIVE.get('shots'):
        ap.add_argument('--shot', action='append', choices=ARCHIVE['shots'], help='只下载对应镜头，可多次使用')
    args=ap.parse_args()
    if getattr(args,'join',False):
        args.group=['master']
        args.offline=True
    if args.list or not (args.group or args.asset or getattr(args,'shot',None)):
        print(ARCHIVE['repo'], ARCHIVE['version'])
        for g in groups:
            rows=[r for r in FILES.values() if g in r['groups']]
            print(f"{g:12} {len(rows):2} 项  {sum(r['size'] for r in rows)/1e6:10.2f} MB")
        if ARCHIVE.get('shots'):
            print('   '.join(ARCHIVE['shots']))
        print('使用 --group all 恢复当前发行版的全部非重复内容。')
        return
    root=args.dest.resolve()
    cache=(args.cache or root/'Downloads').resolve()
    selected=set(args.group or [])
    shots=set(getattr(args,'shot',None) or [])
    rows=[r for r in FILES.values() if selected.intersection(r['groups']) or r.get('shot') in shots]
    picked=[r for r in FILES.values() if r in rows or r['name'] in (args.asset or [])]
    print(f"共 {len(picked)} 个文件，下载上限 {sum(r['size'] for r in picked)/1e9:.3f} GB")
    parts=[]
    for i, r in enumerate(picked,1):
        name=r['name']
        print(f'[{i}/{len(picked)}] {name}',flush=True)
        q=fetch(r, cache, args.offline or args.verify)
        if r not in rows or args.verify or args.no_extract:
            continue
        if r['target']=='zip':
            unpack(q,root)
        elif r['target']=='part':
            parts.append(q)
        elif r['target']:
            out=safe_path(root,r['target'])
            place([q.open('rb')],out,r['sha'])
    if parts:
        job=ARCHIVE['join']
        if [q.name for q in parts] != job['names']:
            raise ValueError('缺少分卷或次序错误')
        out=safe_path(root,job['target'])
        print('正在合并 ' + out.name,flush=True)
        place((q.open('rb') for q in parts),out,job['sha'])
        if out.stat().st_size != job['size']:
            raise ValueError('母版大小错误')
    print('校验完成', cache if (args.verify or args.no_extract or not rows) else root)

if __name__=='__main__':
    try:
        main()
    except (OSError, RuntimeError, ValueError, zipfile.BadZipFile) as err:
        raise SystemExit(str(err))
