let asr;
self.onmessage=async ({data})=>{
  try{
    if(!asr){
      postMessage({type:'status',message:'Loading speech recognition engine…'});
      const {pipeline,env}=await import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1');
      env.allowLocalModels=false;
      if(env.backends.onnx.wasm)env.backends.onnx.wasm.numThreads=1;
      asr=await pipeline('automatic-speech-recognition','onnx-community/whisper-tiny',{device:'wasm',dtype:'q8',progress_callback:p=>{
        if(p.status==='progress')postMessage({type:'progress',progress:p.progress,message:'Downloading '+(p.file||'model weights')+'…'});
        if(p.status==='ready')postMessage({type:'status',message:'Model loaded.'});
      }});
    }
    postMessage({type:'status',message:'Transcribing audio locally. This may take a while…'});
    const options={task:data.task,chunk_length_s:30,stride_length_s:5,return_timestamps:true};
    if(data.language)options.language=data.language;
    const result=await asr(data.audio,options);
    const rows=(result.chunks||[]).filter(c=>c.text?.trim()).map(c=>{
      const start=Math.max(0,Math.min(data.duration,c.timestamp?.[0]??0));
      return {start,end:Math.max(start,Math.min(data.duration,c.timestamp?.[1]??data.duration)),text:c.text.trim()};
    });
    postMessage({type:'result',text:result.text?.trim()||'',rows});
  }catch(e){postMessage({type:'error',message:e.message||String(e)})}
};
