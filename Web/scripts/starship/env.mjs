import {createHash} from 'node:crypto';
import {existsSync,readFileSync} from 'node:fs';
import {mkdir,copyFile,readFile,stat,writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import {resolve,join,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';

export const here=fileURLToPath(new URL('./',import.meta.url)),root=resolve(here,'../..');
export const source=resolve(process.env.STARSHIP_ROOT||join(root,'../Starship_F5'));
export const scratch=join(root,'output/starship');
export const drafts=process.env.STARSHIP_TEST_ASSETS;
export const release=process.argv.includes('--release');
if(release&&drafts) throw Error('Preview inputs are not allowed on a release build.');
export const site=join(scratch,release?'site':'preview');
export const deps=[process.env.STARSHIP_DEPS,join(root,'node_modules'),join(source,'Source/Viewer/node_modules'),join(here,'node_modules')].filter(Boolean);
const req=createRequire(import.meta.url);
export const dep=n=>req(req.resolve(n,{paths:[...deps.map(dirname),here]}));
export const file=p=>join(here,p);
export const raw=p=>readFileSync(p,'utf8').replace(/^\uFEFF/,'');
export const json=p=>JSON.parse(raw(join(source,p)));
export const hash=(bytes)=>createHash('sha256').update(bytes).digest('hex');
export function input(p) {
  const original=join(source,p);
  if(!release&&drafts&&!existsSync(original)&&existsSync(join(drafts,p)))return join(drafts,p);
  return original;
}
export const written=new Set();
export async function init(){
  await mkdir(join(site,'files'),{recursive:true});
  await mkdir(join(scratch,'assets'),{recursive:true});
}
export async function output(name,data,ext){
  if(!/^[a-z0-9_-]+$/i.test(name))throw Error(name);
  const digest=hash(data);
  const rel='files/'+name.toLowerCase()+'.'+digest.slice(0,14)+'.'+ext;
  const target=join(site,rel);
  if(!existsSync(target)||hash(await readFile(target))!==digest)await writeFile(target,data);
  written.add(rel);
  return rel;
}
export async function cached(key,builder) {
  const label=hash(JSON.stringify(key));
  const path=join(scratch,'assets',label);
  if(existsSync(path)&&existsSync(path+'.sha')){
    const bytes=await readFile(path);
    if(hash(bytes)===raw(path+'.sha'))return bytes;
  }
  const bytes=await builder();
  if(!bytes?.length)throw Error('Empty media');
  await writeFile(path,bytes);
  await writeFile(path+'.sha',hash(bytes));
  return bytes;
}
export async function inputKey(p) {
  const s=await stat(p);
  return [p,s.size,s.mtimeMs];
}
