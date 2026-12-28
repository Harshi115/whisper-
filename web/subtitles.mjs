export function timestamp(sec,separator='.'){
  const t=Math.max(0,Math.round((Number.isFinite(sec)?sec:0)*1000));
  const pad=(n,l=2)=>String(n).padStart(l,'0');
  return pad(Math.floor(t/3600000))+':'+pad(Math.floor(t/60000)%60)+':'+pad(Math.floor(t/1000)%60)+separator+pad(t%1000,3);
}
export function subtitles(rows,vtt=false){
  return (vtt?'WEBVTT\n\n':'')+rows.map((r,i)=>(vtt?'':(i+1)+'\n')+timestamp(r.start,vtt?'.':',')+' --> '+timestamp(r.end,vtt?'.':',')+'\n'+r.text.trim().replaceAll('-->','→')).join('\n\n')+'\n';
}
