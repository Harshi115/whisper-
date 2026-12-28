import {timestamp,subtitles} from './subtitles.mjs';
const $=id=>document.getElementById(id), run=$('run'), status=$('status'), audio=$('audio'), output=$('output');
let file, url, worker, recorder, stream, parts=[], started=0, timer, selectedDuration=0, busy=false, chunks=[];
function updateWords(){ $('words').textContent=output.value.trim()?output.value.trim().split(/\s+/).length:0; }
function controls(){
  run.disabled=!file||busy||recorder?.state==='recording';
  $('file').disabled=busy;$('record').disabled=busy;$('language').disabled=busy;$('task').disabled=busy;
  $('cancel').hidden=!busy;
  $('txt').disabled=$('copy').disabled=!output.value.trim();
  $('srt').disabled=$('vtt').disabled=!chunks.length;
}
function setFile(f){
  if(busy||!f)return;
  if(!f.size||f.size>35*1024*1024){status.textContent='Choose a non-empty audio file under 35 MB.';return;}
  if(url)URL.revokeObjectURL(url);file=f;url=URL.createObjectURL(f);audio.src=url;audio.hidden=false;
  $('filename').textContent=f.name+' · '+(f.size/1048576).toFixed(2)+' MB';status.textContent='Audio ready. Choose a language and transcribe.';output.value='';output.disabled=true;chunks=[];selectedDuration=0;$('duration').textContent='—';$('meta').textContent='Ready';renderChunks();updateWords();controls();
}
$('file').onchange=e=>setFile(e.target.files[0]);$('drop').ondragover=e=>{e.preventDefault();$('drop').classList.add('drag')};$('drop').ondragleave=()=>$('drop').classList.remove('drag');$('drop').ondrop=e=>{e.preventDefault();$('drop').classList.remove('drag');setFile(e.dataTransfer.files[0]);};
audio.onloadedmetadata=()=>{if(Number.isFinite(audio.duration))$('duration').textContent=timestamp(audio.duration).slice(0,8);};
$('record').onclick=async()=>{
  if(recorder?.state==='recording'){recorder.stop();$('record').disabled=true;return;}
  try{
    stream=await navigator.mediaDevices.getUserMedia({audio:true});parts=[];recorder=new MediaRecorder(stream);
    recorder.ondataavailable=e=>{if(e.data.size)parts.push(e.data)};
    recorder.onstop=()=>{
      clearInterval(timer);stream.getTracks().forEach(t=>t.stop());const mime=recorder.mimeType||'audio/webm';const ext=mime.includes('mp4')?'m4a':mime.includes('ogg')?'ogg':'webm';
      $('record').textContent='● Record microphone';$('record').disabled=false;setFile(new File(parts,'recording.'+ext,{type:mime}));controls();
    };
    recorder.onerror=()=>{stream.getTracks().forEach(t=>t.stop());clearInterval(timer);status.textContent='Recording failed.'};
    recorder.start();started=Date.now();$('record').textContent='■ Stop recording';status.textContent='Recording…';controls();timer=setInterval(()=>{let t=(Date.now()-started)/1000;status.textContent='Recording… '+timestamp(t).slice(0,8);if(t>=480&&recorder.state==='recording')recorder.stop()},1000);
  }catch(e){stream?.getTracks().forEach(t=>t.stop());status.textContent='Microphone unavailable. Allow access or upload an audio file.';}
};
async function decode(f){
  const ctx=new AudioContext();try{
    const decoded=await ctx.decodeAudioData(await f.arrayBuffer());if(!decoded.duration||decoded.duration>480)throw Error('Choose a recording no longer than eight minutes.');
    selectedDuration=decoded.duration;const offline=new OfflineAudioContext(1,Math.ceil(decoded.duration*16000),16000),source=offline.createBufferSource();source.buffer=decoded;source.connect(offline.destination);source.start();const mixed=await offline.startRendering();return new Float32Array(mixed.getChannelData(0));
  }finally{await ctx.close();}
}
function stop(){busy=false;$('progress').hidden=true;controls();}
function getWorker(){
  if(!worker){
    worker=new Worker('./worker.mjs',{type:'module'});
    worker.onmessage=({data})=>{
      if(data.type==='progress'){$('progress').hidden=false;$('progress').value=Math.max(0,Math.min(100,data.progress||0));status.textContent=data.message;}
      else if(data.type==='status'){$('progress').hidden=false;$('progress').removeAttribute('value');status.textContent=data.message;}
      else if(data.type==='result'){output.value=data.text;output.disabled=false;chunks=data.rows;renderChunks();updateWords();$('meta').textContent=data.text?'Complete':'No speech found';status.textContent=data.text?'Transcription complete. Review and export your result.':'No recognizable speech detected.';stop();}
      else if(data.type==='error'){status.textContent='Transcription failed: '+data.message;stop();worker.terminate();worker=null;}
    };
    worker.onerror=()=>{status.textContent='Model worker could not load. Check your internet connection and try again.';stop();worker.terminate();worker=null;};
  }
  return worker;
}
let runId=0;
run.onclick=async()=>{
  if(!file||busy)return;const id=++runId;busy=true;controls();$('meta').textContent='Processing';status.textContent='Decoding and resampling audio…';$('progress').hidden=false;$('progress').removeAttribute('value');
  try{const samples=await decode(file);if(id!==runId)return;$('duration').textContent=timestamp(selectedDuration).slice(0,8);getWorker().postMessage({audio:samples,language:$('language').value,task:$('task').value,duration:selectedDuration},[samples.buffer]);}
  catch(e){if(id!==runId)return;status.textContent='Unable to process audio: '+e.message;stop();$('meta').textContent='Ready';}
};
$('cancel').onclick=()=>{runId++;if(worker){worker.terminate();worker=null;}status.textContent='Canceled.';$('meta').textContent='Ready';stop()};
$('task').onchange=()=>run.textContent=$('task').value==='translate'?'Translate to English →':'Transcribe audio →';
output.oninput=()=>{updateWords();controls();};
function renderChunks(){
  $('segments').textContent=chunks.length;const container=$('chunks');container.replaceChildren();
  chunks.forEach((row,i)=>{const item=document.createElement('div');item.className='chunk';const time=document.createElement('small');time.textContent=timestamp(row.start).slice(3,8)+' — '+timestamp(row.end).slice(3,8);const text=document.createElement('textarea');text.setAttribute('aria-label','Subtitle segment '+(i+1));text.value=row.text;text.oninput=()=>row.text=text.value;item.append(time,text);container.append(item)});
}
function download(text,ext,type){const link=document.createElement('a');const u=URL.createObjectURL(new Blob([text],{type}));link.href=u;link.download='whisper-studio.'+ext;link.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(output.value);status.textContent='Transcript copied.'}catch{status.textContent='Copy is unavailable; select the transcript and copy it manually.'}};
$('txt').onclick=()=>download(output.value,'txt','text/plain');$('srt').onclick=()=>download(subtitles(chunks),'srt','text/plain');$('vtt').onclick=()=>download(subtitles(chunks,true),'vtt','text/vtt');
controls();
