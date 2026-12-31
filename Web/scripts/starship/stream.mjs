// Supplementary aligned ranges for the public showreel. Manual 4K, 1080p
// and 720p still use the full progressive encodes and their existing URLs.
import {existsSync} from 'node:fs';
import {mkdir,copyFile,rename,writeFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {input,hash,raw,scratch,source,site,written} from './env.mjs';
import {indexMP4} from './fragments.cjs';
const ff=process.env.FFMPEG||'ffmpeg';
export async function addStreaming(show,sha){
  const src=input('Starship_Showcase.mp4'),audio=join(site,show.tracks[0].src);
  const srcHash=await sha(src),audioHash=await sha(audio);
  const points=JSON.parse(raw(join(source,'Source/Showcase/captions.json'))).map(x=>x[0]);
  assert.equal(points.length,35);
  assert.equal(points[0],0);
  const cache=join(scratch,'exports');
  await mkdir(cache,{recursive:true});
  const sets=[];
  for(const [h,rate] of [[1080,3850],[720,2030],[540,1080]]){
    const key='auto-'+h;
    const vf='scale='+h*16/9+':'+h+':in_range=tv:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709';
    const opts=['-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1','-c:a','copy','-vf',vf,
      '-c:v','libx264','-threads','10','-preset','veryslow','-profile:v','high','-level:v','4.1','-crf','17',
      '-maxrate',rate+'k','-bufsize',rate+'k','-x264-params','ref=4:bframes=5:b-adapt=2:open-gop=0:scenecut=0:force-cfr=1:aq-mode=3:rc-lookahead=72:sync-lookahead=6:vbv-init=0.88',
      '-g','30','-keyint_min','1','-r:v','30','-pix_fmt','yuv420p','-force_key_frames',points.join(','),
      '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
      '-video_track_timescale','90000','-movflags','+frag_keyframe+delay_moov+default_base_moof+skip_trailer','-use_editlist','1'];
    const base=hash(JSON.stringify([0,srcHash,audioHash,opts])).slice(0,16);
    const file=join(cache,key+'.'+base+'.mp4');
    if(!existsSync(file)||!existsSync(file+'.sha')||raw(file+'.sha')!==await sha(file)){
      const tmp=join(cache,key+'.working.mp4');
      console.log('Encoding adaptive',h);
      execFileSync(ff,['-v','error','-xerror','-nostdin','-y','-threads','4','-filter_threads','3','-i',src,'-i',audio,...opts,tmp],{windowsHide:true});
      indexMP4(tmp,3600,true);
      await rename(tmp,file);
      await writeFile(file+'.sha',await sha(file));
    }
    const d=await sha(file),rel='files/'+key+'.'+d.slice(0,14)+'.mp4';
    const dest=join(site,rel);
    if(!existsSync(dest)||await sha(dest)!==d)await copyFile(file,dest);
    written.add(rel);
    const part={src:rel,...indexMP4(dest,3600,true)};
    if(sets.length){
      assert.deepEqual(part.ranges.map(x=>x[0]),sets[0].ranges.map(x=>x[0]));
      assert.equal(part.type,sets[0].type);
    }
    sets.push(part);
    console.log(key,part.ranges.length,'ranges',part.bytes,'bytes');
  }
  show.fast={...sets[0],alternates:sets.slice(1)};
}
