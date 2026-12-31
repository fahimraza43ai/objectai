"""ObjectTrack AI — browser-local live detection and temporary object tracking."""
import streamlit as st

st.set_page_config(page_title="ObjectTrack AI", page_icon="◎", layout="wide", initial_sidebar_state="collapsed")

HTML = """
<div class="ot">
  <aside class="controls">
    <div class="brand"><span class="mark">◎</span><div><strong>ObjectTrack AI</strong><small>Vision workspace</small></div></div>
    <div class="section-title">Target objects <span id="selected-count" class="tag">0 selected</span></div>
    <input id="search" type="search" placeholder="Search 80 object classes…" aria-label="Search object classes">
    <div class="row small-actions"><button id="all">Select all</button><button id="none">Clear</button></div>
    <div id="classes" class="class-list"></div>
    <div class="section-title settings-title">Detection settings</div>
    <label class="range-label" for="confidence">Confidence <strong id="confidence-value">30%</strong></label>
    <input type="range" id="confidence" min="10" max="90" value="30" step="5">
    <div class="confidence-hint">30% recommended for webcam footage. High thresholds may hide valid objects.</div>
    <button id="sensitivity">Reset confidence to 30%</button>
    <label class="range-label" for="rate">Max inference rate <strong id="rate-value">8 FPS</strong></label>
    <input type="range" id="rate" min="2" max="15" value="8" step="1">
    <label class="toggle"><input type="checkbox" id="mirror" checked> Mirror camera</label>
    <label class="toggle"><input type="checkbox" id="trails" checked> Show movement trails</label>
    <div class="privacy">Camera frames stay in your browser. No facial recognition, recording or uploads.</div>
  </aside>
  <main class="workspace">
    <header><div><span class="overline">REAL-TIME COMPUTER VISION</span><h1>Live object tracking</h1><p>Choose objects, start your camera and watch the detector track them.</p></div><span id="status" class="status" role="status">Camera off</span></header>
    <div class="metrics">
      <div><small>Objects in view</small><b id="visible">0</b></div>
      <div><small>Tracks created</small><b id="unique">0</b></div>
      <div><small>Inference FPS</small><b id="fps">—</b></div>
      <div><small>Inference latency</small><b id="latency">—</b></div>
    </div>
    <section class="panel feed">
      <div class="panel-top"><span><i class="dot" id="dot"></i> Webcam feed</span><small id="resolution">Camera disconnected</small></div>
      <div class="stage">
        <video id="camera" muted playsinline autoplay></video>
        <canvas id="overlay"></canvas>
        <div id="placeholder" class="placeholder"><div class="viewfinder">◎</div><h2>Ready to detect</h2><p>Start the webcam and allow camera access. The pretrained model loads on first use.</p></div>
      </div>
      <div class="toolbar"><button class="primary" id="start">Start webcam</button><button id="stop" disabled>Stop</button><button id="capture" disabled>Save snapshot</button><button id="reset" disabled>Reset tracking</button></div>
      <div id="notice" class="notice" aria-live="polite">Select at least one object from the list to begin.</div>
      <div id="raw-diagnostics" class="diagnostics" hidden></div>
    </section>
    <section class="panel objects"><div class="panel-top"><span>Active detections</span><small>Current camera frame</small></div><div id="detections" class="table-wrap"><p class="empty">No active detections.</p></div></section>
    <footer>ObjectTrack AI · Fahim Raza · TensorFlow.js / COCO-SSD · Track IDs are temporary and approximate.</footer>
  </main>
</div>
"""

CSS = """
*{box-sizing:border-box} .ot{font-family:Inter,system-ui,sans-serif;color:#172a38;display:grid;grid-template-columns:278px minmax(0,1fr);gap:22px;background:#f3f6f8;padding:18px;border-radius:16px;line-height:1.45}button,input{font:inherit}button{cursor:pointer;border:1px solid #d7e1e5;border-radius:8px;background:#fff;color:#233b4b;padding:9px 13px;font-weight:650;font-size:13px}button:hover:not(:disabled){border-color:#00847e;color:#006e69}button:disabled{opacity:.43;cursor:not-allowed}button.primary{background:#087d75;border-color:#087d75;color:#fff}button.primary:hover:not(:disabled){background:#006c65;color:white}button:focus-visible,input:focus-visible{outline:2px solid #087d75;outline-offset:2px}.controls{background:#fff;border:1px solid #dce5e9;border-radius:12px;padding:17px;min-width:0}.brand{display:flex;align-items:center;gap:10px;padding-bottom:18px;border-bottom:1px solid #e5ecef}.mark{background:#087d75;color:white;display:grid;place-items:center;width:38px;height:38px;border-radius:10px;font-size:27px}.brand strong{display:block;font-size:17px;letter-spacing:-.4px}.brand small,small{color:#667b88;font-size:12px}.section-title{display:flex;align-items:center;justify-content:space-between;gap:5px;font-weight:700;font-size:13px;margin:18px 0 10px}.tag{font-weight:600;background:#e4f4f1;color:#006c65;padding:4px 7px;border-radius:6px;font-size:10px;white-space:nowrap}input[type=search]{width:100%;border:1px solid #dbe5e9;border-radius:8px;padding:10px;background:#f8fafb;color:#172a38;font-size:12px}.row{display:flex;gap:8px}.small-actions{margin:9px 0}.small-actions button{flex:1;padding:6px 4px;font-size:11px}.class-list{height:300px;overflow:auto;padding-right:5px;scrollbar-width:thin}.category{font-size:10px;color:#687f8c;font-weight:750;text-transform:uppercase;letter-spacing:.055em;margin:11px 0 3px}.class-option{display:flex;align-items:center;gap:8px;padding:7px 4px;border-radius:6px;font-size:13px;cursor:pointer}.class-option:hover{background:#edf6f5}.class-option[hidden],.class-list>div[hidden]{display:none}.class-option input,.toggle input,input[type=range]{accent-color:#087d75}.class-option input,.toggle input{width:16px;height:16px;margin:0;flex-shrink:0}.settings-title{border-top:1px solid #e5ecef;padding-top:17px}.range-label{display:flex;justify-content:space-between;font-size:12px;margin-top:13px}.range-label strong{color:#087d75}.controls input[type=range]{width:100%;margin:5px 0 8px}.toggle{display:flex;gap:8px;align-items:center;font-size:12px;margin:11px 0}.privacy{border-top:1px solid #e5ecef;padding-top:13px;margin-top:17px;color:#637784;font-size:11px}.workspace{min-width:0}header{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin:4px 0 16px}h1{font-size:30px;margin:2px 0 3px;letter-spacing:-1.2px;line-height:1.2}header p{font-size:13px;margin:0;color:#647985}.overline{font-size:10px;letter-spacing:.1em;font-weight:800;color:#087d75}.status{white-space:nowrap;background:#e8edf0;color:#4e6471;border-radius:30px;padding:7px 12px;font-weight:700;font-size:11px}.status.live{background:#d8f4e9;color:#006b4c}.status.error{background:#fff0e8;color:#a14512}.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:15px}.metrics>div{background:white;border:1px solid #dce5e9;border-radius:10px;padding:12px 14px}.metrics small{display:block;line-height:1.3}.metrics b{display:block;font-size:26px;letter-spacing:-.7px;margin-top:4px}.panel{background:white;border:1px solid #dce5e9;border-radius:12px;overflow:hidden;margin-bottom:14px}.panel-top{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:12px 14px;font-size:13px;font-weight:700}.dot{display:inline-block;width:8px;height:8px;background:#a4b4bc;border-radius:50%;margin-right:5px}.dot.live{background:#1eb880}.stage{position:relative;background:#111f29;aspect-ratio:16/9;overflow:hidden;display:grid;place-items:center}.stage video,.stage canvas{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}.stage canvas{pointer-events:none;z-index:2}.stage video{z-index:1}.placeholder{z-index:3}.confidence-hint{font-size:11px;color:#637784;margin:2px 0 8px}#sensitivity{width:100%;font-size:11px;padding:6px}.diagnostics{font-size:12px;background:#f4f8f8;border-top:1px solid #dce5e9;padding:9px 14px;color:#395563;overflow-wrap:anywhere}.diagnostics[hidden]{display:none}.stage video{display:none}.stage video.on{display:block}.placeholder{position:absolute;inset:0;display:grid;align-content:center;justify-items:center;text-align:center;color:#e7f4f5;padding:18px;background:radial-gradient(ellipse at center,#233d4c,#111f29 68%)}.placeholder[hidden]{display:none}.placeholder p{font-size:12px;color:#b9cbd3;max-width:290px;margin:0}.placeholder h2{font-size:21px;margin:12px 0 6px}.viewfinder{font-size:48px;line-height:1;color:#79d0c4}.toolbar{padding:11px 14px;display:flex;flex-wrap:wrap;gap:8px}.notice{padding:0 14px 13px;font-size:12px;color:#647985;overflow-wrap:anywhere}.notice.error{color:#ac4719}.table-wrap{max-height:260px;overflow:auto}.empty{font-size:13px;color:#667b88;margin:8px 14px 17px}table{border-collapse:collapse;width:100%;font-size:12px;text-align:left}th,td{padding:9px 14px;border-top:1px solid #e7edf0}th{color:#687e8a;font-size:11px;background:#f8fafb}td:first-child{font-weight:700}footer{font-size:11px;color:#6a808b;padding:2px 3px 8px}@media(max-width:850px){.ot{grid-template-columns:1fr;padding:10px;gap:12px}.class-list{height:190px}.controls{padding:13px}.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}header{flex-wrap:wrap}h1{font-size:25px}}
"""

JS = r"""
const GROUPS = {
  "People & transport":["person","bicycle","car","motorcycle","airplane","bus","train","truck","boat"],
  "Street":["traffic light","fire hydrant","stop sign","parking meter","bench"],
  "Animals":["bird","cat","dog","horse","sheep","cow","elephant","bear","zebra","giraffe"],
  "Personal items":["backpack","umbrella","handbag","tie","suitcase"],
  "Sports":["frisbee","skis","snowboard","sports ball","kite","baseball bat","baseball glove","skateboard","surfboard","tennis racket"],
  "Food & kitchen":["bottle","wine glass","cup","fork","knife","spoon","bowl","banana","apple","sandwich","orange","broccoli","carrot","hot dog","pizza","donut","cake"],
  "Furniture":["chair","couch","potted plant","bed","dining table","toilet"],
  "Electronics":["tv","laptop","mouse","remote","keyboard","cell phone"],
  "Home & accessories":["microwave","oven","toaster","sink","refrigerator","book","clock","vase","scissors","teddy bear","hair drier","toothbrush"]
};
const CLASSES=Object.values(GROUPS).flat();
const COLORS=["#43e8c4","#ffd36b","#75b9ff","#f8a1df","#ff9f80","#c1b4ff"];
const scriptCache=new Map();
function script(url,globalName){
  if(window[globalName])return Promise.resolve();
  if(scriptCache.has(url))return scriptCache.get(url);
  const promise=new Promise((resolve,reject)=>{
    const s=document.createElement("script");s.src=url;s.async=true;
    const timer=setTimeout(()=>{s.remove();reject(new Error("Model library download timed out."));},45000);
    s.onload=()=>{clearTimeout(timer);window[globalName]?resolve():reject(new Error("Model library did not initialize."));};
    s.onerror=()=>{clearTimeout(timer);s.remove();reject(new Error("Could not download AI libraries. Check internet access and CDN blocking."));};
    document.head.append(s);
  });
  scriptCache.set(url,promise);promise.catch(()=>scriptCache.delete(url));return promise;
}
let modelPromise=null;
async function loadModel(){
  if(!modelPromise){
    modelPromise=(async()=>{
      await script("https://cdn.jsdelivr.net/npm/@tensorflow/tfjs@4.22.0/dist/tf.min.js","tf");
      await window.tf.ready();
      await script("https://cdn.jsdelivr.net/npm/@tensorflow-models/coco-ssd@2.2.3/dist/coco-ssd.min.js","cocoSsd");
      return window.cocoSsd.load({base:"lite_mobilenet_v2"});
    })();
    modelPromise.catch(()=>{modelPromise=null;});
  }
  return modelPromise;
}
function iou(a,b){
  const x=Math.max(a[0],b[0]),y=Math.max(a[1],b[1]);
  const w=Math.max(0,Math.min(a[0]+a[2],b[0]+b[2])-x),h=Math.max(0,Math.min(a[1]+a[3],b[1]+b[3])-y);
  const inter=w*h;return inter/Math.max(1,a[2]*a[3]+b[2]*b[3]-inter);
}
const MODEL_MIN_SCORE=0.10;
function validPredictions(predictions){
  return predictions.filter(p=>CLASSES.includes(p.class)&&Number.isFinite(p.score)&&Array.isArray(p.bbox)&&p.bbox.length===4&&p.bbox.every(Number.isFinite)&&p.bbox[2]>0&&p.bbox[3]>0);
}
function filterPredictions(predictions,selected,threshold){
  return validPredictions(predictions).filter(p=>selected.has(p.class)&&p.score>=threshold);
}
class Tracker {
  constructor(){this.reset();}
  reset(){this.tracks=new Map();this.next=1;}
  update(detections,now){
    for(const [id,t] of this.tracks)if(now-t.time>1300)this.tracks.delete(id);
    const pairs=[];
    for(let i=0;i<detections.length;i++)for(const [id,t] of this.tracks){
      if(t.cls!==detections[i].class)continue;
      const score=iou(t.box,detections[i].bbox);
      if(score>=.22)pairs.push({i,id,score});
    }
    pairs.sort((a,b)=>b.score-a.score);
    const assigned=new Map(),used=new Set();
    for(const p of pairs)if(!assigned.has(p.i)&&!used.has(p.id)){assigned.set(p.i,p.id);used.add(p.id);}
    return detections.map((d,i)=>{
      const id=assigned.get(i)??this.next++;
      const old=this.tracks.get(id),b=d.bbox;
      const trail=[...(old?.trail??[]),[b[0]+b[2]/2,b[1]+b[3]/2]].slice(-16);
      const t={id,cls:d.class,box:b,score:d.score,time:now,trail};
      this.tracks.set(id,t);return t;
    });
  }
}
export default function({parentElement}){
  const q=id=>parentElement.querySelector("#"+id);
  const video=q("camera"),canvas=q("overlay"),ctx=canvas.getContext("2d"),list=q("classes");
  const selected=new Set(["person","cell phone","laptop","bottle"]);
  const tracker=new Tracker();let active=[],stream=null,model=null,token=0,running=false,busy=false,timer=null,disposed=false,fps=0,lastEnd=0,selectionVersion=0;
  const inputCanvas=document.createElement("canvas"),inputCtx=inputCanvas.getContext("2d",{willReadFrequently:true});
  const options=[];
  for(const [group,labels] of Object.entries(GROUPS)){
    const section=document.createElement("div");const heading=document.createElement("div");heading.className="category";heading.textContent=group;section.append(heading);
    for(const label of labels){
      const row=document.createElement("label");row.className="class-option";
      const box=document.createElement("input");box.type="checkbox";box.checked=selected.has(label);box.value=label;
      const name=document.createElement("span");name.textContent=label;row.append(box,name);section.append(row);
      box.onchange=()=>{box.checked?selected.add(label):selected.delete(label);selectionChanged();};
      options.push({row,box,label,section});
    }list.append(section);
  }
  function selectionChanged(){
    selectionVersion++;
    for(const o of options)o.box.checked=selected.has(o.label);
    q("selected-count").textContent=selected.size+" selected";
    active=active.filter(t=>selected.has(t.cls));for(const [id,t] of tracker.tracks)if(!selected.has(t.cls))tracker.tracks.delete(id);
    q("start").disabled=running||busy||!selected.size;updateTable();draw();
    if(!running&&!busy)message(selected.size?"Ready. Click Start webcam to begin.":"Select at least one object.");
  }
  q("search").oninput=()=>{
    const value=q("search").value.trim().toLowerCase();
    for(const o of options)o.row.hidden=!o.label.includes(value);
    for(const section of list.children)section.hidden=!Array.from(section.querySelectorAll(".class-option")).some(row=>!row.hidden);
  };
  q("all").onclick=()=>{CLASSES.forEach(c=>selected.add(c));selectionChanged();};
  q("none").onclick=()=>{selected.clear();selectionChanged();};
  q("confidence").oninput=()=>{q("confidence-value").textContent=q("confidence").value+"%";selectionVersion++;active=active.filter(t=>t.score>=Number(q("confidence").value)/100);updateTable();draw();};
  q("sensitivity").onclick=()=>{q("confidence").value="30";q("confidence").oninput();};
  q("rate").oninput=()=>q("rate-value").textContent=q("rate").value+" FPS";
  q("mirror").onchange=()=>{video.style.transform=q("mirror").checked?"scaleX(-1)":"";draw();};
  q("trails").onchange=draw;
  function message(text,error=false){q("notice").textContent=text;q("notice").classList.toggle("error",error);}
  function status(text,kind=""){q("status").textContent=text;q("status").className="status "+kind;q("dot").classList.toggle("live",kind==="live");}
  function updateTable(){
    q("visible").textContent=active.length;q("unique").textContent=tracker.next-1;
    const target=q("detections");target.replaceChildren();
    if(!active.length){const p=document.createElement("p");p.className="empty";p.textContent="No active detections.";target.append(p);return;}
    const table=document.createElement("table"),head=document.createElement("thead"),hr=document.createElement("tr");
    for(const s of ["Track ID","Object","Confidence"]){const th=document.createElement("th");th.textContent=s;hr.append(th);}head.append(hr);table.append(head);
    const body=document.createElement("tbody");
    for(const t of active){const row=document.createElement("tr");for(const [i,v] of ["#"+t.id,t.cls,Math.round(t.score*100)+"%"].entries()){const td=document.createElement("td");td.textContent=v;if(i===0)td.style.color="#087d75";row.append(td);}body.append(row);}
    table.append(body);target.append(table);
  }
  function draw(){
    ctx.clearRect(0,0,canvas.width,canvas.height);
    if(!canvas.width||!running)return;
    const mir=q("mirror").checked,w=canvas.width;
    for(const t of active){
      const [x,y,bw,bh]=t.box,px=mir?w-x-bw:x,col=COLORS[(t.id-1)%COLORS.length];
      ctx.strokeStyle=col;ctx.lineWidth=Math.max(3,w/220);ctx.strokeRect(px,y,bw,bh);
      if(q("trails").checked&&t.trail.length>1){ctx.beginPath();for(let j=0;j<t.trail.length;j++){const [a,b]=t.trail[j];const k=mir?w-a:a;j?ctx.lineTo(k,b):ctx.moveTo(k,b);}ctx.stroke();}
      const size=Math.max(12,w/43);ctx.font="bold "+size+"px system-ui";const label=t.cls+" #"+t.id+" · "+Math.round(t.score*100)+"%";
      const tw=ctx.measureText(label).width+12,ly=Math.max(0,y-size-9),lx=Math.max(0,Math.min(px,w-tw));
      ctx.fillStyle=col;ctx.fillRect(lx,ly,tw,size+9);ctx.fillStyle="#10232d";ctx.fillText(label,lx+6,ly+size+1);
    }
  }
  function releaseStream(s){s?.getTracks().forEach(t=>t.stop());}
  function stop(reason="Camera stopped.",error=false){
    token++;running=false;clearTimeout(timer);timer=null;releaseStream(stream);stream=null;video.srcObject=null;video.classList.remove("on");q("placeholder").hidden=false;
    active=[];tracker.tracks.clear();draw();updateTable();q("fps").textContent="—";q("latency").textContent="—";q("resolution").textContent="Camera disconnected";
    q("raw-diagnostics").hidden=true;status(error?"Camera error":"Camera off",error?"error":"");message(reason,error);
    q("start").disabled=busy||!selected.size;q("stop").disabled=true;q("capture").disabled=true;q("reset").disabled=true;
  }
  function schedule(myToken,delay){if(running&&myToken===token)timer=setTimeout(()=>infer(myToken),delay);}
  async function infer(myToken){
    if(!running||myToken!==token)return;
    const begin=performance.now(),version=selectionVersion;
    try{
      if(video.readyState>=2&&video.videoWidth){
        const vw=video.videoWidth,vh=video.videoHeight,scale=Math.min(1,640/Math.max(vw,vh));
        const iw=Math.max(1,Math.round(vw*scale)),ih=Math.max(1,Math.round(vh*scale));
        if(inputCanvas.width!==iw||inputCanvas.height!==ih){inputCanvas.width=iw;inputCanvas.height=ih;}
        if(canvas.width!==vw||canvas.height!==vh){canvas.width=vw;canvas.height=vh;tracker.reset();}
        inputCtx.drawImage(video,0,0,iw,ih);
        // Keep model candidate collection independent of display confidence.
        // High slider values no longer discard the diagnostic model output.
        const predictions=selected.size?validPredictions(await model.detect(inputCanvas,60,MODEL_MIN_SCORE)):[];
        if(!running||myToken!==token)return;
        if(version!==selectionVersion){schedule(myToken,0);return;}
        const now=performance.now();
        const threshold=Number(q("confidence").value)/100;
        const matched=filterPredictions(predictions,selected,threshold);
        active=tracker.update(matched.map(p=>({...p,bbox:p.bbox.map((v,i)=>v*(i%2?vh/ih:vw/iw))})),now);
        const measured=lastEnd?1000/Math.max(1,now-lastEnd):0;fps=fps?fps*.75+measured*.25:measured;lastEnd=now;
        q("fps").textContent=fps?fps.toFixed(1):"—";q("latency").textContent=Math.round(now-begin)+" ms";q("resolution").textContent=vw+" × "+vh;updateTable();draw();
        const raw=q("raw-diagnostics");raw.hidden=!selected.size;
        const top=[...predictions].sort((a,b)=>b.score-a.score).slice(0,5);
        raw.textContent="Model candidates (before display filter): "+predictions.length+
          (top.length?" · "+top.map(p=>p.class+" "+Math.round(p.score*100)+"%").join(" | "):" · No candidates at 10% model floor.")+
          " · Showing "+matched.length+" at "+Math.round(threshold*100)+"%.";
        if(!selected.size)message("No classes selected. Select objects to resume detection.");
        else if(matched.length)message("Live · only selected classes above the confidence threshold are displayed.");
        else if(predictions.some(p=>selected.has(p.class)))message("Selected objects were detected below the display threshold. Lower the confidence slider.");
        else if(predictions.length)message("Model sees other object classes. Select the relevant class or use Select all.");
        else message("No model candidates. Improve lighting, move the object closer, or try a different angle.");
      }
      schedule(myToken,Math.max(0,1000/Number(q("rate").value)-(performance.now()-begin)));
    }catch(e){if(myToken===token)stop("Inference failed: "+(e.message||"unknown error"),true);}
  }
  q("start").onclick=async()=>{
    if(busy||running||!selected.size)return;
    if(!navigator.mediaDevices?.getUserMedia){status("Camera unavailable","error");message("Open this app directly in Chrome or Edge using HTTPS (or localhost).",true);return;}
    busy=true;const mine=++token;q("start").disabled=true;q("stop").disabled=false;status("Starting…");message("Allow camera access in your browser.");
    try{
      const s=await navigator.mediaDevices.getUserMedia({video:{width:{ideal:640},height:{ideal:480},facingMode:"user"},audio:false});
      if(mine!==token||disposed){releaseStream(s);return;}
      stream=s;video.srcObject=s;await video.play();if(mine!==token||disposed)return;
      video.classList.add("on");video.style.transform=q("mirror").checked?"scaleX(-1)":"";q("placeholder").hidden=true;
      for(const tr of stream.getVideoTracks())tr.addEventListener("ended",()=>{if(mine===token)stop("Camera disconnected.",true);},{once:true});
      status("Loading model…");message("Downloading COCO-SSD on first use. Keep this tab open.");
      model=await loadModel();if(mine!==token||disposed)return;
      tracker.reset();active=[];lastEnd=0;fps=0;running=true;status("Live","live");q("capture").disabled=false;q("reset").disabled=false;schedule(mine,0);
    }catch(e){
      if(mine===token){const hints={NotAllowedError:"Camera permission denied. Allow camera access in your browser.",NotFoundError:"No webcam detected.",NotReadableError:"Camera is busy or unavailable. Close other apps using it."};stop(hints[e.name]||("Unable to start: "+(e.message||"unknown error")),true);}
    }finally{busy=false;if(!disposed){q("start").disabled=running||!selected.size;q("stop").disabled=!running;}}
  };
  q("stop").onclick=()=>stop();
  q("reset").onclick=()=>{selectionVersion++;tracker.reset();active=[];updateTable();draw();};
  q("capture").onclick=()=>{
    if(!running||!video.videoWidth)return;
    const c=document.createElement("canvas");c.width=video.videoWidth;c.height=video.videoHeight;const g=c.getContext("2d");
    if(q("mirror").checked){g.translate(c.width,0);g.scale(-1,1);}g.drawImage(video,0,0,c.width,c.height);g.setTransform(1,0,0,1,0,0);g.drawImage(canvas,0,0);
    c.toBlob(blob=>{if(!blob)return;const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="objecttrack-"+Date.now()+".jpg";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);},"image/jpeg",.9);
  };
  const pageHide=()=>stop();window.addEventListener("pagehide",pageHide);
  selectionChanged();
  return ()=>{disposed=true;stop();window.removeEventListener("pagehide",pageHide);};
}
"""

st.markdown("<style>.block-container{max-width:1480px;padding-top:2.8rem;padding-bottom:1rem} [data-testid='stHeader']{background:transparent}</style>", unsafe_allow_html=True)
if not hasattr(st.components, "v2"):
    st.error("Please upgrade Streamlit: pip install 'streamlit>=1.64,<2'")
else:
    # Embed the trusted CSS in the HTML, avoiding Streamlit's file/glob resolver.
    detector = st.components.v2.component(
        "objecttrack_live", html="<style>" + CSS + "</style>" + HTML, js=JS
    )
    detector(key="objecttrack_workspace")
