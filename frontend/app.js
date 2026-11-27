const $ = id => document.getElementById(id);
const post = async (path, data) => {
  const res = await fetch('/api/' + path, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
  if (!res.ok) throw Error('Request failed');
  return res.json();
};
let questions, config, phase='home', index=0, keyboard=false, generation=0, mic=null, audio=null;
let timer, misses=0, pending, row, picked='', busy=false, session, latest;
const recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
function caption(te,en) {
  $('te').textContent=te;
  $('en').textContent=en;
}
function stop() {
  generation++;
  clearTimeout(timer);
  if (mic) {mic.cancel(); mic=null;}
  if (audio) {audio.pause(); audio=null;}
  window.speechSynthesis?.cancel();
  $('mic').classList.remove('listening');
  $('status').textContent=keyboard?'Keyboard practice':'Tap to speak';
}
function button(host,text,fn) {
  const b=document.createElement('button');
  b.type='button'; b.textContent=text; b.onclick=fn; $(host).append(b);
}
function board(values,kind='compare') {
  $('board').replaceChildren();
  values.forEach((value,i)=>{
    if(i && kind==='add') $('board').append('+');
    const [a,b=1]=value.split('/').map(Number);
    const fig=document.createElement('figure');
    fig.className='roti';
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
    svg.setAttribute('viewBox','-52 -52 104 104');
    for(let j=0;j<b;j++){
      const point=k=>[48*Math.sin(k*2*Math.PI/b),-48*Math.cos(k*2*Math.PI/b)].join(' ');
      const shape=document.createElementNS(svg.namespaceURI,b===1?'circle':'path');
      if(b===1) shape.setAttribute('r',48);
      else shape.setAttribute('d','M0 0 L'+point(j)+' A48 48 0 0 1 '+point(j+1)+' Z');
      shape.setAttribute('fill',j<a?'#e5a052':'#f3d9a5');
      shape.setAttribute('stroke','#76552e');shape.setAttribute('stroke-width','1.6');svg.append(shape);
    }
    const label=document.createElement('figcaption');label.textContent=value;
    fig.append(svg,label);$('board').append(fig);
  });
}
async function say(te,en,done,slow=false) {
  stop();caption(te,en);const token=generation;
  if(keyboard){done?.();return;}
  const finish=()=>{if(token===generation)done?.();};
  try{
    const res=await fetch('/api/tts',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:te,slow})});
    if(!res.ok)throw Error();
    const blob=await res.blob();if(token!==generation)return;
    const url=URL.createObjectURL(blob);audio=new Audio(url);
    audio.onended=()=>{URL.revokeObjectURL(url);finish();};
    await audio.play();
  }catch{
    if(token!==generation)return;
    const voice=window.speechSynthesis?.getVoices().find(v=>v.lang.startsWith('te'));
    if(!voice){finish();return;}
    const line=new SpeechSynthesisUtterance(te);line.voice=voice;line.rate=slow ? 0.75 : 0.95;
    line.onend=finish;line.onerror=finish;window.speechSynthesis.speak(line);
  }
}
function listen(){
  if(busy||phase==='end'||$('panel').open)return;
  keyboard=false;stop();const token=generation;
  const active=()=>token===generation;
  const denied=()=>{stop();$('status').textContent='Microphone unavailable. Type your words below.';};
  $('mic').classList.add('listening');$('status').textContent='Listening…';$('live').textContent='';
  if(recognition){
    const r=new recognition();r.lang='te-IN';r.interimResults=true;
    mic={cancel:()=>{r.onend=r.onerror=r.onresult=null;r.abort();}};
    r.onresult=e=>{
      if(!active())return;
      const result=e.results[e.results.length-1];$('live').textContent=result[0].transcript;
      if(result.isFinal)submit(result[0].transcript,result[0].confidence);
    };
    r.onerror=e=>{if(active())e.error==='no-speech'?retry(true):denied();};
    r.onend=()=>{if(active())retry(true);};
    try{r.start();}catch{denied();return;}
    timer=setTimeout(()=>{if(active())retry(true);},8000);
  }else if(config?.sarvam && navigator.mediaDevices && window.MediaRecorder){
    navigator.mediaDevices.getUserMedia({audio:true}).then(stream=>{
      const release=()=>stream.getTracks().forEach(t=>t.stop());
      if(!active()){release();return;}
      const recorder=new MediaRecorder(stream), chunks=[];
      mic={cancel:()=>{recorder.onstop=null;if(recorder.state==='recording')recorder.stop();release();}};
      recorder.ondataavailable=e=>chunks.push(e.data);
      recorder.onstop=async()=>{
        release();if(!active())return;
        const data=new FormData();data.append('file',new Blob(chunks,{type:recorder.mimeType}),'speech.'+(recorder.mimeType.includes('mp4')?'mp4':'webm'));
        try{const res=await fetch('/api/stt',{method:'POST',body:data});if(!res.ok)throw Error();
          const result=await res.json();if(active())submit(result.transcript);
        }catch{if(active())denied();}
      };
      recorder.start();timer=setTimeout(()=>recorder.stop(),8000);
    }).catch(denied);
  }else denied();
}
const q=()=>questions[index];
const current=()=>phase==='check'?q().check:q();
function prompt(){
  const item=current();board(item.operands,item.kind);
  $('progress').textContent='Question '+(index+1)+' of 5 · '+(phase==='check'?'Fresh check':'Explain your thinking');
  say(item.te,item.en,()=>{if(!keyboard)listen();});
}
function retry(silent=false){
  stop();misses++;
  if(misses>=2 && ['main','check'].includes(phase)){
    $('choices').replaceChildren();
    current().choices.forEach(v=>button('choices',v,()=>{
      picked=v;$('choices').replaceChildren();
      say('ఎందుకో చెప్పు.','You chose '+v+'. Tell me why.',()=>{if(!keyboard)listen();});
    }));
  }
  if(misses===1 && silent && ['main','check'].includes(phase)){
    say(current().te,current().en,()=>{if(!keyboard)listen();},true);return;
  }
  const hint=misses>=2;
  say(hint?'ఒకే పరిమాణం రొట్టెలను ఊహించు.':'సరిగ్గా వినపడలేదు. దగ్గరగా మళ్లీ చెప్పు.',
    hint?'Picture two equal rotis. Tap the mic to try again.':'Please say that again, a little closer.',
    ()=>{if(!hint&&!keyboard)listen();});
}
function start(byKeyboard){
  if(!questions)return;
  stop();keyboard=byKeyboard;phase='main';index=0;misses=0;picked='';
  session={id:crypto.randomUUID(),rows:[]};$('skip').hidden=true;$('entry').hidden=false;
  $('mic').disabled=false;$('actions').replaceChildren();prompt();
}
async function submit(raw,confidence=null){
  if(!questions||busy||phase==='end')return;
  const words=String(raw||'').trim().slice(0,1600);stop();$('live').textContent=words;
  if(!words || (confidence>0 && confidence<.5)){retry();return;}
  if(phase==='home'){
    if(/fraction|practi[cs]|భిన్న|సాధన|ఫ్రాక్ష|ప్రాక్టీ/i.test(words))start(keyboard);
    else say('భిన్నాలు సాధన అని చెప్పు.','Say “practise fractions” to begin.',()=>{if(!keyboard)listen();});
    return;
  }
  if(phase==='confirm'){
    if(/^(no\b|కాదు|లేదు|నో)/i.test(words))confirmAnswer(false);
    else if(/^(yes\b|yeah|అవును|అవున|యెస్|సరే)/i.test(words))confirmAnswer(true);
    else say('అవునా, కాదా?','Is that what you meant? Say yes or no.',()=>{if(!keyboard)listen();});
    return;
  }
  if(phase==='followup'){
    row.followup=words;phase='feedback';
    $('actions').replaceChildren();button('actions','Continue to check',check);
    say(latest.feedback_te,latest.feedback_en,()=>{if(!keyboard)check();});return;
  }
  if(!['main','check'].includes(phase))return;
  busy=true;const transcript=picked?(picked+' because '+words).slice(0,1600):words;
  try{
    const result=await post('analyze',{question_id:index+1,stage:phase,transcript,confidence});
    if(result.action==='retry'){busy=false;retry();return;}
    if(result.action==='hint'){busy=false;say(result.followup_te||result.readback_te,result.followup_en||result.readback_en,()=>{if(!keyboard)listen();});return;}
    pending={stage:phase,result,transcript};phase='confirm';misses=0;picked='';
    $('choices').replaceChildren();$('actions').replaceChildren();
    button('actions','Yes · అవును',()=>confirmAnswer(true));button('actions','Try again · కాదు',()=>confirmAnswer(false));
    busy=false;say(result.readback_te,result.readback_en,()=>{if(!keyboard)listen();});
  }catch{lastError('Could not reach the tutor. Send your explanation again.');}
  finally{busy=false;}
}
function lastError(message){$('status').textContent=message;}
function check(){
  if(phase!=='feedback')return;
  phase='check';misses=0;$('actions').replaceChildren();prompt();
}
function confirmAnswer(yes){
  if(phase!=='confirm')return;
  stop();$('actions').replaceChildren();const {stage,result,transcript}=pending;
  if(!yes){phase=stage;prompt();return;}
  if(stage==='check'){row.check=transcript;row.passed=result.tag==='CORRECT';saveRow();return;}
  latest=result;row={question_id:index+1,explanation:transcript,english:result.transcript_en||result.reason_summary_en||'',tag:result.tag,followup:'',check:'',passed:null};
  if(result.tag==='CORRECT'){phase='praise';button('actions','Continue',saveRow);say(result.feedback_te,result.feedback_en,()=>{if(!keyboard)saveRow();});return;}
  phase='followup';
  if(result.tag==='ADD_ACROSS')board([q().answer]);
  say(result.followup_te,result.followup_en,()=>{if(!keyboard)listen();});
}
async function saveRow(){
  if(busy||!['confirm','praise','save'].includes(phase))return;
  busy=true;stop();phase='save';$('actions').replaceChildren();
  session.rows[index]=row;
  try{
    await post('sessions',session);
    index++;misses=0;$('live').textContent='';
    if(index<questions.length){phase='main';prompt();return;}
    phase='end';$('progress').textContent='5 of 5 complete';$('entry').hidden=true;$('mic').disabled=true;
    button('actions','New practice',()=>start(keyboard));
    say('బాగా చేశావు. నీ వివరణలు టీచర్ చూస్తారు.','Well done. Your teacher can now see what you explained.');
  }catch{lastError('Could not save this question. Try again.');button('actions','Retry save',saveRow);}
  finally{busy=false;}
}
$('entry').onsubmit=e=>{e.preventDefault();keyboard=true;const input=$('answer');const words=input.value;input.value='';submit(words);};
$('skip').onclick=()=>start(true);$('mic').onclick=listen;
$('teacher').onclick=()=>{stop();$('records').replaceChildren();$('teacherstatus').textContent='';$('pin').value='';$('panel').showModal();};
$('close').onclick=()=>$('panel').close();
$('unlock').onsubmit=async e=>{
  e.preventDefault();$('records').replaceChildren();
  try{
    const res=await fetch('/api/sessions',{headers:{'X-Teacher-Pin':$('pin').value}});
    if(!res.ok)throw Error(res.status===403?'Check the teacher PIN.':'Could not open notebook.');
    const sessions=await res.json();$('teacherstatus').textContent=sessions.length?'Recent practice sessions':'Completed questions will appear here.';
    sessions.forEach(s=>{
      const title=document.createElement('h3');title.textContent='Practice · '+s.created+' UTC';$('records').append(title);
      s.rows.forEach(r=>{
        const article=document.createElement('article');
        ['Q'+r.question_id+' · '+r.tag,r.explanation,'English interpretation: '+r.english,'Follow-up: '+(r.followup||'Skipped'),'Check: '+(r.passed===null?'Skipped':(r.passed?'Passed':'Needs practice')+' · '+r.check)].forEach(t=>{
          const p=document.createElement('p');p.textContent=t;article.append(p);
        });$('records').append(article);
      });
    });
  }catch(error){$('teacherstatus').textContent=error.message;}
};
board(['1/3','1/2']);
Promise.all([fetch('/api/questions').then(r=>r.json()),fetch('/api/config').then(r=>r.json())])
  .then(([items,settings])=>{questions=items;config=settings;})
  .catch(()=>lastError('Could not load practice. Refresh to try again.'));
