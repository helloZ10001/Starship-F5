'use strict';
// Byte-accurate index of FFmpeg's independently decodable MP4 fragments.
// Pair every moof/mdat box with the actual first packet presentation time.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
function indexMP4(path,frames,audio) {
 const file=fs.readFileSync(path),ranges=[];
 let avc='';
 for(let pos=0;pos<file.length;){
   let bytes=file.readUInt32BE(pos),kind=file.toString('ascii',pos+4,pos+8);
   assert(bytes>=8 && pos+bytes<=file.length);
   if(kind==='moov'){
     const k=file.indexOf('avcC',pos);
     assert(k>=pos && k<pos+bytes-8);
     avc=file.subarray(k+5,k+8).toString('hex');
   }else if(kind==='moof'){
     assert.equal(file.toString('ascii',pos+bytes+4,pos+bytes+8),'mdat');
     ranges.push([null,pos]);
   }
   pos+=bytes;
 }
 assert(avc&&ranges.length>0&&ranges[0][1]<=32768);
 const raw=execFileSync(process.env.FFPROBE||'ffprobe',['-v','error','-select_streams','v:0','-show_entries','packet=pts,pos,flags','-of','json',path],{encoding:'utf8',windowsHide:true,maxBuffer:4096*1024});
 const packets=JSON.parse(raw).packets;
 assert.equal(packets.length,frames);
 let i=0,presentation=0;
 for(const p of packets){
   if(!p.flags.startsWith('K'))continue;
   const t=Number(p.pts)/3000;
   assert(Number.isInteger(t)&&t<frames);
   assert(i===0?t===0:(t>presentation&&t-presentation<=(audio?30:12)));
   assert(Number(p.pos)>ranges[i][1]&&Number(p.pos)<(ranges[i+1]?.[1]||file.length));
   ranges[i++][0]=t;presentation=t;
 }
 assert.equal(i,ranges.length);
 assert(frames-presentation<=(audio?30:12));
 assert.deepEqual(packets.map(p=>p.pts/3000).sort((a,b)=>a-b),Array.from({length:frames},(_,n)=>n));
 return {frames,bytes:file.length,ranges,init:file.subarray(0,ranges[0][1]).toString('base64'),type:'video/mp4; codecs="avc1.'+avc+(audio?', mp4a.40.2':'')+'"'};
}
module.exports={indexMP4};
