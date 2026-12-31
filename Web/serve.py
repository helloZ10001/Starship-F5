"""Serve the stand-alone exhibition locally with byte-range support. Python 3.10+."""
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import sys,re,os,urllib.parse
class Media(SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def _fail(self,code,extra=None):
        self.send_response(code)
        if extra:self.send_header(*extra)
        self.send_header('Content-Length','0')
        self.end_headers()
    def _send(self,head):
        if self.headers.get('Host','').split(':')[0] not in ('localhost','127.0.0.1'):return self._fail(403)
        p=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        if '\x00' in p or '\\' in p or ':' in p:return self._fail(400)
        name=(ROOT/p.lstrip('/')).resolve()
        if name.is_dir():name=(name/'index.html').resolve()
        if not name.is_relative_to(ROOT) or not name.is_file():return self._fail(404)
        length=name.stat().st_size
        start,end=0,length-1
        req=self.headers.get('Range')
        if req:
            part=re.fullmatch(r'bytes=(\d*)-(\d*)',req)
            if not part or req=='bytes=-':return self._fail(416,('Content-Range',f'bytes */{length}'))
            lo,hi=part.groups()
            if lo:start=int(lo);end=min(end,int(hi)) if hi else end
            else:start=max(0,length-int(hi))
            if start>end:return self._fail(416,('Content-Range',f'bytes */{length}'))
        self.send_response(206 if req else 200)
        mime={'.bin':'application/octet-stream','.mp4':'video/mp4','.m4s':'video/mp4','.m3u8':'application/vnd.apple.mpegurl','.vtt':'text/vtt; charset=utf-8','.css':'text/css; charset=utf-8','.js':'text/javascript; charset=utf-8','.html':'text/html; charset=utf-8','.webp':'image/webp','.svg':'image/svg+xml'}.get(name.suffix,self.guess_type(str(name)))
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(end-start+1))
        self.send_header('Accept-Ranges','bytes')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-cache')
        if req:self.send_header('Content-Range',f'bytes {start}-{end}/{length}')
        self.end_headers()
        if head:return
        try:
            with name.open('rb') as f:
                f.seek(start)
                remain=end-start+1
                while remain:
                    b=f.read(min(remain,256*1024))
                    if not b:break
                    self.wfile.write(b);remain-=len(b)
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):return
    def handle(self):
        # Browsers cancel byte requests when a viewer scrubs to another chapter.
        try:super().handle()
        except (ConnectionResetError,ConnectionAbortedError,BrokenPipeError):pass
    def do_GET(self):self._send(False)
    def do_HEAD(self):self._send(True)
    def log_message(self,*args):pass
if __name__=='__main__':
    ROOT=Path(__file__).resolve().parent/'site'
    if not (ROOT/'index.html').is_file():sys.exit('Extract the Web archive before running this file.')
    with ThreadingHTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 8177),Media) as srv:
        print('http://127.0.0.1:%d/'%srv.server_port,flush=True)
        try:srv.serve_forever()
        except KeyboardInterrupt:pass