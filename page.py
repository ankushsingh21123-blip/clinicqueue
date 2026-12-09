PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ClinicQueue</title><style>
body{font-family:system-ui,sans-serif;max-width:680px;margin:22px auto;padding:0 14px;background:#f5f8fb;color:#16232e}
h1{margin:0 0 2px}.card{background:#fff;border-radius:12px;padding:14px;margin:12px 0;box-shadow:0 1px 4px #0001}
input{padding:8px;border:1px solid #ccdae6;border-radius:8px;box-sizing:border-box;width:100%;margin:3px 0}
button{padding:8px 12px;border:0;border-radius:8px;background:#17607f;color:#fff;cursor:pointer;margin:3px 4px 3px 0}
button.alt{background:#7d8f9c}small{color:#5b6d7a}#msg{color:#a3240f;min-height:1.2em}
table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:5px 6px;border-bottom:1px solid #eef3f7;text-align:left}
.big{font-size:28px;font-weight:700;color:#17607f}</style></head><body>
<h1>ClinicQueue</h1><small>Demo project, synthetic data. Token queue with estimated waits.</small>
<div class="card"><div><span class="big" id="wc">0</span> waiting &middot; <span id="sv">0</span> served</div>
<input id="name" placeholder="Patient name"><button id="add">Issue token</button><button class="alt" id="next">Call next</button><button class="alt" id="reset">Reset day</button></div>
<div id="msg"></div><div class="card"><b>Waiting</b><div id="list"></div></div>
<script>
const msg=t=>document.getElementById('msg').textContent=t||'';
async function api(u,m,b){const r=await fetch(u,{method:m||'GET',headers:{'Content-Type':'application/json'},body:b?JSON.stringify(b):undefined});
const j=await r.json();if(!r.ok)throw new Error(j.error);return j}
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function render(q){document.getElementById('wc').textContent=q.waiting_count;document.getElementById('sv').textContent=q.served_today;
document.getElementById('list').innerHTML='<table><tr><th>Token</th><th>Name</th><th>Est. wait</th></tr>'+
q.waiting.map(w=>'<tr><td>'+w.token+'</td><td>'+esc(w.name)+'</td><td>'+w.estimated_wait_minutes+' min</td></tr>').join('')+'</table>'}
async function load(){render(await api('/api/queue'))}
document.getElementById('add').onclick=async()=>{try{msg();const r=await api('/api/patients','POST',{name:name.value});msg('Token '+r.token);name.value='';load()}catch(e){msg(e.message)}};
document.getElementById('next').onclick=async()=>{try{msg();const q=await api('/api/queue/next','POST');msg('Called token '+q.called.token+' ('+q.called.name+')');render(q)}catch(e){msg(e.message)}};
document.getElementById('reset').onclick=async()=>{try{msg();render(await api('/api/queue/reset','POST'))}catch(e){msg(e.message)}};
load();</script></body></html>"""
