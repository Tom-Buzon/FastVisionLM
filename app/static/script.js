let selectedFile = null;

function byId(id){ return document.getElementById(id); }
function show(el){ el.classList.remove('hidden'); }
function hide(el){ el.classList.add('hidden'); }

async function loadConfig(){
  const res = await fetch('/config'); const cfg = await res.json();
  byId('cfg_default').value = cfg.default_prompt || '';
  byId('cfg_mnt').value = cfg.max_new_tokens ?? 128;
  byId('cfg_temp').value = cfg.temperature ?? 0;
  byId('cfg_top_p').value = cfg.top_p ?? 0.95;
  byId('max_new_tokens').value = cfg.max_new_tokens ?? 128;
  byId('temperature').value = cfg.temperature ?? 0;
  byId('top_p').value = cfg.top_p ?? 0.95;
}

function setupDrop(){
  const drop = byId('drop'), fileInput = byId('file'), prev = byId('preview');
  const pick = () => fileInput.click();
  drop.addEventListener('click', pick);
  drop.addEventListener('dragover', e=>{ e.preventDefault(); drop.style.opacity='0.9'; });
  drop.addEventListener('dragleave', e=>{ e.preventDefault(); drop.style.opacity='1'; });
  drop.addEventListener('drop', e=>{
    e.preventDefault(); drop.style.opacity='1';
    const f = e.dataTransfer.files[0]; if(!f) return;
    selectedFile = f; const url = URL.createObjectURL(f);
    prev.src = url; show(prev);
  });
  fileInput.addEventListener('change', (e)=>{
    const f = e.target.files[0]; if(!f) return;
    selectedFile = f; const url = URL.createObjectURL(f);
    prev.src = url; show(prev);
  });
}

async function runDescribe(){
  if(!selectedFile){ alert('Choose an image first'); return; }
  const fd = new FormData();
  fd.append('image', selectedFile);
  const p = byId('prompt').value.trim();
  if(p) fd.append('prompt', p);
  fd.append('max_new_tokens', byId('max_new_tokens').value);
  fd.append('temperature', byId('temperature').value);
  fd.append('top_p', byId('top_p').value);
  const res = await fetch('/describe', { method:'POST', body: fd });
  const pre = byId('json'); const box = byId('result');
  if(!res.ok){
    const txt = await res.text();
    pre.textContent = `Error ${res.status}: ${txt}`; show(box); return;
  }
  const json = await res.json();
  pre.textContent = JSON.stringify(json, null, 2); show(box);
}

async function saveCfg(){
  const body = {
    default_prompt: byId('cfg_default').value,
    max_new_tokens: Number(byId('cfg_mnt').value),
    temperature: Number(byId('cfg_temp').value),
    top_p: Number(byId('cfg_top_p').value),
  };
  const res = await fetch('/config', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body) });
  if(!res.ok){ alert('Failed to save'); return; }
  await loadConfig(); alert('Saved.');
}

function copyJSON(){
  const txt = byId('json').textContent;
  navigator.clipboard.writeText(txt).then(()=>{
    alert('Copied.');
  });
}

setupDrop();
loadConfig();
byId('run').addEventListener('click', runDescribe);
byId('save_cfg').addEventListener('click', saveCfg);
byId('copy').addEventListener('click', copyJSON);
