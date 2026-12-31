import {verifyDisplay} from './display.mjs';
// Validate the content-addressed, public allowlist. No other file under
// output/starship is an input to the transfer or to the preview server.
import {resolve,join,dirname,extname} from 'node:path';
import {readFileSync as read,writeFileSync as write,statSync,lstatSync,realpathSync,existsSync} from 'node:fs';
import {createReadStream} from 'node:fs';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../../', import.meta.url)),scratch=join(root,'output/starship');
const release=process.argv.includes('--release');
const site=join(scratch,release?'site':'preview');
const report=JSON.parse(read(join(scratch,release?'release.json':'preview.json')));
const pack=process.argv.includes('--pack');
const ff=process.env.FFMPEG||'ffmpeg';
const expected={'.html':5,'.webp':234,'.css':5,'.js':7,'.mp4':release?10:7,'.vtt':2,'.txt':1,'.bin':16,'.jpg':1};
async function hash(path) {
  const h=createHash('sha256');
  for await(const b of createReadStream(path))h.update(b);
  return h.digest('hex');
}
assert.equal(release,report.release);
assert(!pack||release,'Only production exports are eligible for transfer');
assert(realpathSync(site)===resolve(site));
const counters={},seen=new Set(),all=Object.keys(report.files).sort();
let total=0;
for(const rel of all){
  assert.match(rel,/^(index\.html|files\/[a-z0-9_-]+\.[a-f0-9]{14}\.(?:html|webp|css|js|jpg|mp4|vtt|txt|bin))$/);
  const file=join(site,rel),spec=report.files[rel],ext=extname(rel);
  assert.ok(lstatSync(file).isFile()&&realpathSync(file)===resolve(file),rel);
  assert(spec.size>0&&statSync(file).size===spec.size);
  assert.equal(await hash(file),spec.sha256,rel);total+=spec.size;
  if(rel!=='index.html')assert(rel.includes('.'+spec.sha256.slice(0,14)+'.'));
  if(['.js','.html','.css'].includes(ext)){
    const src=read(file,'utf8');
    assert(!/file:\/\/|C:[\\/]Users[\\/]|archive-proof|\.cache\/starship/i.test(src),rel);
    for(const m of src.matchAll(/files\/[a-z0-9_-]+\.[a-f0-9]{14}\.[a-z0-9]+/g)){
      assert(report.files[m[0]],'Unpublished local reference '+m[0]);seen.add(m[0]);
    }
  }
  if(ext==='.vtt'){
    const v=read(file,'utf8');assert(v.startsWith('WEBVTT\n\n'));
    assert.equal(v.split(' --> ').length-1,rel.includes('description.')?35:19);
  }
  counters[ext]=(counters[ext]||0)+1;
}
assert.deepEqual(counters,expected);
const listing=all.find(f=>f.startsWith('files/inventory.'));
const data=(await import('node:zlib')).gunzipSync(read(join(site,listing))).toString('utf8');
assert(!/file:\/\/|[a-z]:[\\/]Users[\\/]|\.cache\/|archive-proof/i.test(data));
const details=JSON.parse(data);
assert.equal(details.manifest.parts.length,502);
assert.equal(details.studies.studies.length,8);
assert.equal(Object.keys(details.sizes).length,9);
for(const [path,n] of Object.entries(details.sizes)){
  assert.match(path,/^\.\.\/files\/parts-\d+\.[a-f0-9]{14}\.bin$/);
  const f=path.slice(3);
  assert.equal(report.files[f].size,n);
  seen.add(f);
}
assert.equal(Object.keys(details.pages).length,88);
for(const [id,[path,start,len]] of Object.entries(details.pages)){
  const file=read(join(site,path.slice(3)));
  assert(start>=0&&len>0&&start+len<=file.length);
  const [n,k]=details.manifest.blocks[id];
  const block=(await import('node:zlib')).gunzipSync(file.subarray(start,start+len));
  assert.equal(block.length,n*24+k*(n>65534?4:2));
}
const desk=report.manifest.kit;
assert(desk.url.endsWith('.html')&&report.files[desk.url]);
assert.equal(report.files[desk.packet].size,desk.size);
verifyDisplay(read(join(site,desk.packet)));
const planes=report.manifest.sections;
assert(planes.url.endsWith('.html')&&report.files[planes.url]);
const metadata=(await import('node:zlib')).gunzipSync(read(join(site,planes.meta))).toString('utf8');
assert(!/file:\/\/|[a-z]:[\\/]Users[\\/]|\.cache\/|archive-proof/i.test(metadata));
const section=JSON.parse(metadata);
assert.equal(section.parts.length,651);assert.equal(section.tiles.filter(Boolean).length,18350);
const triangles=read(join(site,planes.geometry));
let prev=0;
for(const [n,k,i,end] of section.blocks){
  assert.equal(i,prev);
  const bytes=(await import('node:zlib')).gunzipSync(triangles.subarray(i,end));
  assert.equal(bytes.length,n*12+k*(n>65534?4:2));
  prev=end;
}
assert.equal(prev,triangles.length);
for(const name of all)if(name!=='index.html')assert(seen.has(name),'Not referenced '+name);
const home=read(join(site,'index.html'),'utf8');
for(const ref of Object.values(report.home))assert(home.includes(ref),'Exhibition fingerprint: '+ref);
const {films,items,model,starbase}=report.manifest;
assert.equal(items.filter(i=>i.group==='pad').length,24);
assert.ok(report.files[starbase.url]&&starbase.url.endsWith('.html'));
for(const [key,id] of [['stack','launch'],['catch','recovery']]){
  const mesh=all.find(name=>name.startsWith('files/'+id+'.')&&name.endsWith('.bin'));
  assert.equal(report.files[mesh]?.size,starbase[key]);
}
assert.equal(items.length,112);
assert.equal(new Set(items.map(k=>k.id)).size,112);
assert.equal(report.files[model.url].size,model.size);
assert.deepEqual(films.map(f=>[f.seconds,f.chapters.length,f.tracks.length]),[[120,10,3],[70,19,2],[8,6,2]]);
assert.equal(films[0].chapters[0][0],0);
assert.equal(films[0].chapters[0][1],'一片瓦的背面');
if(release){
  const {fast}=films[0],fp=process.env.FFPROBE||'ffprobe';
  const {indexMP4}=await import('./fragments.cjs');
  const {alternates,...top}=fast;
  assert.equal(alternates.length,2);
  const audioHash=p=>execFileSync(ff,['-v','error','-nostdin','-i',p,'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-'],{encoding:'utf8',windowsHide:true}).trim();
  const reference=audioHash(join(site,films[0].tracks[0].src));
  let cadence;
  for(const [stream,q] of [[top,1080],[alternates[0],720],[alternates[1],540]]){
    const p=join(site,stream.src);
    assert.equal(stream.src,'files/auto-'+q+'.'+report.files[stream.src].sha256.slice(0,14)+'.mp4');
    assert.deepEqual(stream,{src:stream.src,...indexMP4(p,3600,true)});
    assert.deepEqual(stream.ranges.map(r=>r[0]),top.ranges.map(r=>r[0]));
    assert.equal(stream.type,top.type);
    const data=JSON.parse(execFileSync(fp,['-v','error','-show_streams','-of','json',p],{encoding:'utf8',windowsHide:true}));
    assert.equal(data.streams.length,2);
    const [video,sound]=data.streams;
    assert.equal(video.width,q*16/9);assert.equal(video.height,q);
    assert.equal(video.r_frame_rate,'30/1');assert.equal(video.avg_frame_rate,'30/1');
    assert.equal(+video.start_time,0);assert.equal(+video.duration,120);
    assert.equal(video.color_space,'bt709');assert.equal(video.color_range,'tv');
    assert.equal(sound.codec_name,'aac');assert.equal(+sound.sample_rate,48000);
    assert(Math.abs(+sound.duration-120)<.023);
    assert.equal(audioHash(p),reference);
    const packets=JSON.parse(execFileSync(fp,['-v','error','-select_streams','a:0','-show_entries','packet=pos,pts,size,duration','-of','json',p],{encoding:'utf8',maxBuffer:8<<20,windowsHide:true})).packets;
    const where=packets.map(pk=>[stream.ranges.findLastIndex(r=>r[1]<=Number(pk.pos)),pk.pts,pk.size,pk.duration]);
    if(cadence)assert.deepEqual(where,cadence);else cadence=where;
    execFileSync(ff,['-v','error','-nostdin','-xerror','-threads','4','-i',p,'-map','0:v:0','-map','0:a:0','-f','null','-'],{windowsHide:true});
    console.log('Verified aligned stream',q,stream.ranges.length,'ranges');
  }
  // Only public playback metadata is in films. The internal source IDs are
  // stripped at build time. Check order, resolutions and hashed paths first.
  const ids=['showcase','study','catch'];
  assert.deepEqual(films.map(f=>f.tracks.map(c=>c.q)),[[720,1080,2160],[720,1080],[720,1080]]);
  for(const [i,f] of films.entries())for(const clip of f.tracks){
    const id=ids[i];
    assert(report.files[clip.src]&&clip.src==='files/'+id+'-'+clip.q+'.'+report.files[clip.src].sha256.slice(0,14)+'.mp4',clip.src);
    const file=join(site,clip.src);
    const expectedResolution=id==='catch'?clip.q+'x'+clip.q*16/9:clip.q*16/9+'x'+clip.q;
    let header='';
    try{
      execFileSync(ff,['-nostdin','-hide_banner','-i',file],{stdio:['ignore','pipe','pipe'],windowsHide:true});
    }catch(e){header=String(e.stderr)}
    assert(header.includes(expectedResolution)&&header.includes('Video: h264')&&header.includes('30 fps'),clip.src);
    if(id==='showcase')assert(/Audio: aac[^\n]*48000 Hz, stereo/.test(header),clip.src);
    else assert(!header.includes('Audio:'),clip.src);
    const time=(new Date(f.seconds*1000)).toISOString().slice(11,19);
    assert(header.includes('Duration: '+time+'.00'));
    const list=execFileSync(ff,['-nostdin','-hide_banner','-loglevel','error','-threads','3','-xerror','-i',file,
      '-progress','pipe:1','-nostats','-f','null','-'],{encoding:'utf8',windowsHide:true});
    assert.equal(Number([...list.matchAll(/^frame=(\d+)/gm)].at(-1)[1]),f.seconds*30);
    console.log('Decoded',id,expectedResolution,f.seconds*30);
  }
}
console.log(release?'RELEASE':'PREVIEW',all.length,'assets',total,'bytes');
if(pack){
  const id='starship-'+report.files['index.html'].sha256.slice(0,14);
  const manifest=join(scratch,id+'.sha256');
  const archive=join(scratch,id+'.tar');
  const list=join(scratch,id+'.txt');
  write(manifest,all.map(f=>report.files[f].sha256+'  '+f+'\n').join(''));
  write(list,all.join('\n')+'\n');
  const bin=process.env.TAR||(process.platform==='win32'?'tar.exe':'tar');
  execFileSync(bin,['-cf',archive,'-C',site,'-T',list],{windowsHide:true});
  const names=execFileSync(bin,['-tf',archive],{encoding:'utf8',windowsHide:true}).trim().split(/\r?\n/);
  assert.deepEqual(names,all);
  const delivery={id,bytes:statSync(archive).size,sha256:await hash(archive),inventory:await hash(manifest),count:all.length};
  write(join(scratch,'transfer.json'),JSON.stringify(delivery,null,2)+'\n');
  console.log(delivery);
}
