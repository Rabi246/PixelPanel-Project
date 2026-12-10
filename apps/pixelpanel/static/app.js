'use strict';
const $ = id => document.getElementById(id);
const token = document.querySelector('meta[name="panel-token"]').content;
let assets = [], state = null, selectedId = null, selectedFile = null, objectUrl = null;
let busy = false, toastTimer, settingsDirty = false, gallerySignature = null;

function message(text, error=false) {
  const toast = $('toast'); toast.textContent = text;
  toast.classList.toggle('error', error); toast.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => toast.hidden=true, error ? 8500 : 3500);
}
async function api(path, options={}) {
  const response = await fetch(path, {...options, headers:{'X-Panel-Token':token,...options.headers}});
  let result;
  try { result = await response.json(); }
  catch { throw new Error('The Pi returned an unexpected response. Check its terminal.'); }
  if (!response.ok) throw new Error(result.error || 'That action could not be completed.');
  return result;
}
const post = (path, body={}) => api(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
function controls() {return {brightness:Number($('brightness').value),rotation:Number($('rotation').value),bgr:$('colorOrder').value==='bgr'};}
function updatePreviewStyle() {
  const value=controls(); $('brightnessValue').value=value.brightness+'%';
  $('previewImage').style.transform=`rotate(${value.rotation}deg)`;
  $('previewImage').style.filter=`brightness(${value.brightness/100})`;
}
function preview(url, label, info, tag) {
  $('previewImage').src=url; $('previewImage').hidden=false; $('screenEmpty').hidden=true;
  $('fileName').textContent=label; $('fileInfo').textContent=info;
  $('selectedFile').hidden=false; $('previewTag').textContent=tag;
  updatePreviewStyle(); updateButton();
}
function updateButton() {
  $('sendButton').disabled=busy || (!selectedId && !selectedFile);
  $('sendText').textContent=busy ? 'Sending…' : selectedFile ? 'Upload & show on panel' : 'Show on panel';
  $('applyButton').disabled=busy; $('clearButton').disabled=busy;
}
function releaseObjectUrl(){if(objectUrl){URL.revokeObjectURL(objectUrl);objectUrl=null;}}
function chooseFile(file) {
  if (!file) return;
  if (file.size>10*1024*1024) {message('Choose an image smaller than 10 MB.',true);return;}
  if (!['image/png','image/gif','image/webp','image/jpeg'].includes(file.type)) {
    message('Choose a PNG, GIF, WebP, or JPG file.',true);return;
  }
  releaseObjectUrl(); objectUrl=URL.createObjectURL(file);selectedFile=file;selectedId=null;
  preview(objectUrl,file.name,`${(file.size/1024).toFixed(1)} KB · ready to upload`,'YOUR PREVIEW');
  renderGallery();
}
function chooseAsset(asset) {
  releaseObjectUrl();selectedFile=null;selectedId=asset.id;$('fileInput').value='';
  preview(asset.preview,asset.name,`64 × 64 · ${asset.frames>1 ? asset.frames+' frames' : 'still image'}`,
          asset.frames>1?'ANIMATED GIF':'PIXEL ART');renderGallery();
}
function renderGallery() {
  const signature=JSON.stringify([assets.map(a=>a.id),selectedId,state?state.current:null]);
  if(signature===gallerySignature)return;
  gallerySignature=signature;
  $('gallery').replaceChildren();$('galleryCount').textContent=assets.length;
  $('galleryEmpty').hidden=assets.length>0;
  for(const asset of assets){
    const button=document.createElement('button');button.className='gallery-tile';button.type='button';
    button.classList.toggle('selected',selectedId===asset.id);button.setAttribute('aria-label','Select '+asset.name);
    button.setAttribute('aria-pressed',String(selectedId===asset.id));
    const img=document.createElement('img');img.src=asset.preview;img.alt='';img.loading='lazy';
    const title=document.createElement('strong');title.textContent=asset.name;
    const description=document.createElement('small');description.textContent='64 × 64 · '+(asset.frames>1?'Animated':'Still image');
    button.append(img,title,description);
    if(state && state.current===asset.id){const live=document.createElement('span');live.className='live-label';live.textContent='SELECTED ON PI';button.append(live);}
    button.addEventListener('click',()=>chooseAsset(asset));$('gallery').append(button);
  }
}
function renderStatus(value) {
  state=value;const display=value.display;
  const error=display.error;
  $('connection').classList.toggle('error',Boolean(error));
  $('connectionText').textContent=error?'Panel unavailable':display.mock?'Preview mode':display.ready?'Panel ready':'Panel starting';
  $('hardwareError').hidden=!error;
  if(error) $('hardwareError').textContent='Your gallery is available, but the panel driver could not start: '+error+'. Check the Pi terminal, wiring, and PIO permissions, then restart the app.';
  const current=assets.find(a=>a.id===value.current);
  $('nowPlaying').textContent=error?'Panel unavailable':current?current.name:'Display is clear';
  if(!settingsDirty){$('brightness').value=value.settings.brightness;$('rotation').value=value.settings.rotation;$('colorOrder').value=value.settings.bgr?'bgr':'rgb';updatePreviewStyle();}
  renderGallery();
}
async function refresh() {
  const [a,s]=await Promise.all([api('/api/assets'),api('/api/status')]);assets=a;renderStatus(s);
}
async function action(fn){
  if(busy)return;busy=true;updateButton();
  try{await fn();}catch(error){message(error.message,true);}finally{busy=false;updateButton();}
}
$('fileInput').addEventListener('change',e=>chooseFile(e.target.files[0]));
$('dropZone').addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();$('fileInput').click();}});
for(const event of ['dragenter','dragover']) $('dropZone').addEventListener(event,e=>{e.preventDefault();$('dropZone').classList.add('drag');});
for(const event of ['dragleave','drop']) $('dropZone').addEventListener(event,e=>{e.preventDefault();$('dropZone').classList.remove('drag');});
$('dropZone').addEventListener('drop',e=>chooseFile(e.dataTransfer.files[0]));
$('removeFile').addEventListener('click',()=>{
  releaseObjectUrl();selectedFile=null;selectedId=null;$('fileInput').value='';
  $('selectedFile').hidden=true;$('previewImage').hidden=true;$('screenEmpty').hidden=false;
  $('previewTag').textContent='NOTHING SELECTED';renderGallery();updateButton();
});
for(const id of ['brightness','rotation','colorOrder']) $(id).addEventListener('input',()=>{settingsDirty=true;updatePreviewStyle();});
$('applyButton').addEventListener('click',()=>action(async()=>{
  const result=await post('/api/settings',controls());settingsDirty=false;renderStatus(result);
  message(result.display.error?'Settings saved. Reconnect the panel to display them.':'Display settings applied.');
}));
$('sendButton').addEventListener('click',()=>action(async()=>{
  if(selectedFile){
    const data=new FormData();data.append('image',selectedFile);data.append('fit',String($('fitInput').checked));
    const asset=await api('/api/upload',{method:'POST',body:data});
    assets=await api('/api/assets');chooseAsset(asset);
  }
  await post('/api/settings',controls());settingsDirty=false;
  renderStatus(await post('/api/show',{id:selectedId}));
  message(state.display.mock?'Playing in preview mode. No physical panel is connected.':'Artwork sent to your panel.');
}));
$('clearButton').addEventListener('click',()=>action(async()=>{
  renderStatus(await post('/api/clear'));message('Display cleared. Your collection is saved.');
}));
refresh().then(()=>{
  const first=assets.find(a=>a.id===state.current)||assets[0];if(first) chooseAsset(first);
}).catch(error=>message(error.message,true));
setInterval(()=>{if(!busy)refresh().catch(()=>{
  $('connectionText').textContent='Pi disconnected';$('connection').classList.add('error');
});},4000);
