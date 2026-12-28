// Local review server for the independent Starship exhibition.
// It only serves the files in the chosen build manifest, on loopback.
import {createServer} from 'node:http';
import {readFileSync,lstatSync,createReadStream,realpathSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join,resolve,extname} from 'node:path';
import {pipeline} from 'node:stream';
const base=fileURLToPath(new URL('../../output/starship/',import.meta.url));
const draft=process.argv.includes('--preview');
const site=join(base,draft?'preview':'site');
const {files,release}=JSON.parse(readFileSync(join(base,draft?'preview.json':'release.json'),'utf8'));
if(draft===release)throw Error('Manifest is for another build');
const slug='/cinema/starship/';
const types={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.bin':'application/octet-stream',
  '.vtt':'text/vtt; charset=utf-8','.txt':'text/plain; charset=utf-8','.webp':'image/webp','.jpg':'image/jpeg','.mp4':'video/mp4'};
const csp="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'";
const server=createServer((req,res)=>{
  const reject=status=>{res.writeHead(status);res.end()};
  if(!['GET','HEAD'].includes(req.method))return reject(405);
  if(!/^((127\.0\.0\.1|localhost):\d+)$/.test(req.headers.host||''))return reject(400);
  const uri=req.url.split('?')[0];
  if(uri==='/'||uri===slug.slice(0,-1)){res.writeHead(302,{location:slug});res.end();return}
  if(!uri.startsWith(slug))return reject(404);
  const rel=uri.slice(slug.length)||'index.html';
  if(!/^(index\.html|files\/[a-z0-9._-]+)$/.test(rel)||!Object.hasOwn(files,rel))return reject(404);
  try{
    const p=join(site,rel);
    if(realpathSync(p)!==resolve(p)||!lstatSync(p).isFile())return reject(404);
    const size=files[rel].size;
    if(lstatSync(p).size!==size)return reject(409);
    let start=0,end=size-1;
    res.setHeader('Cache-Control','no-cache');
    res.setHeader('Content-Type',types[extname(rel)]);
    res.setHeader('X-Content-Type-Options','nosniff');
    res.setHeader('Content-Security-Policy',csp);
    res.setHeader('Accept-Ranges','bytes');
    const range=req.headers.range;
    if(range){
      const m=/^bytes=(\d*)-(\d*)$/.exec(range);
      if(!m||(!m[1]&&!m[2]))return reject(416);
      if(!m[1])start=Math.max(0,size-Number(m[2]));
      else {start=Number(m[1]);if(m[2])end=Math.min(Number(m[2]),size-1)}
      if(start>end||start>=size){res.setHeader('Content-Range','bytes */'+size);return reject(416)}
      res.setHeader('Content-Range','bytes '+start+'-'+end+'/'+size);
    }
    res.setHeader('Content-Length',end-start+1);
    res.writeHead(range?206:200);
    if(req.method==='HEAD'){res.end();return}
    pipeline(createReadStream(p,{start,end}),res,()=>{});
  }catch{if(!res.headersSent)reject(404);else res.destroy()}
});
server.listen(Number(process.env.PORT||4327),'127.0.0.1',()=>console.log('http://127.0.0.1:'+server.address().port+slug));
export default server;
