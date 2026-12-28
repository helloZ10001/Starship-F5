'use strict';
// The edit uses 30 fps throughout. The third column is a real source frame,
// not an interpolation index. Negative or zero strides mean reverse or hold.
const list=[
  ['opening',540,1],
  ['sockets',75,706],
  ['layers',135,571],
  ['skin',90,570,-1],
  ['shield',105,376],
  ['canard',105,271],
  ['wing',165,1],
  ['ship',75,186],
  ['section',105,781],
  ['truss',90,886],
  ['dome',75,976],
  ['separate',165,1051],
  ['motor',210,1],
  ['power',105,1816],
  ['pair',105,1711],
  ['array',120,1591],
  ['count',75,1710,0],
  ['K01',150,1],
  ['whole',150,1],
  ['T01',150,1],
  ['H01',75,1],
  ['H02',75,1],
  ['H03',75,1],
  ['H04',75,1],
  ['H06',75,1],
  ['H08',75,1],
  ['H05',75,1],
  ['H09',75,1],
  ['H10',75,1],
  ['H12',75,1],
  ['T02',75,1],
  ['T03',240,1],
  ['T04',120,1],
  ['return',165,1936]
];
const chapters=require('./chapters.json');
const fps=30,shots=[];
let start=0;
for(const [name,n,first,step=1] of list){
  const i=chapters.findLastIndex(([t])=>t*fps<=start);
  shots.push({name,n,first,step,start,end:start+n,chapter:i+1});start+=n;
}
if(start!==fps*138)throw Error('Running time '+start);
for(const [t] of chapters)if(!shots.some(s=>s.start===t*fps))throw Error('Chapter at '+t);
const positions=frame=>{
  if(!Number.isInteger(frame)||frame<1||frame>start)throw Error('Frame '+frame);
  const s=shots.find(s=>s.end>=frame);
  const local=frame-s.start-1;
  return {...s,frame,source:s.first+local*s.step,local,t:local/fps,u:local/(s.n-1)};
};
module.exports={fps,shots,chapters,positions,count:start};
