import os, json, time, urllib.parse
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler

ADMIN_PASS = "548513"
DATA_FILE = "burme_2d_v5.json"
TIMES = ("11:00 AM", "1:00 PM", "3:00 PM", "5:00 PM", "7:00 PM", "9:00 PM")
MM_TZ = timezone(timedelta(hours=6, minutes=30))

def today_str(): return datetime.now(MM_TZ).strftime("%Y/%m/%d")
def is_monday(): return datetime.now(MM_TZ).weekday() == 0

def load_data():
    td = today_str()
    if not os.path.exists(DATA_FILE):
        d = {"date": td, "vals": ["", "", "", "", "", ""], "set_v": "12,380.30", "val_v": "272,370.67", "history": []}
        save_data(d); return d
    with open(DATA_FILE, "r") as f:
        d = json.load(f)
    d.setdefault("history", []); d.setdefault("set_v", "12,380.30"); d.setdefault("val_v", "272,370.67")
    if d.get("date") != td:
        if any(d.get("vals", [])):
            d["history"] = ([{"date": d["date"], "vals": d["vals"]}] + d["history"])[:60]
        d["date"], d["vals"] = td, ["", "", "", "", "", ""]
        save_data(d)
    return d

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

def get_public_state(data):
    if is_monday():
        return {"date": data["date"], "vals": ["Close Day"]*6, "rolling_idx": -1, "set_v": "Close Day", "val_v": "Close Day", "closed": True}
    now = datetime.now(MM_TZ)
    sec = now.hour * 3600 + now.minute * 60 + now.second
    lock_secs = (39590, 46790, 53990, 61190, 68390, 75590)
    pub_vals, rolling_idx = [], -1
    for i in range(6):
        if sec >= lock_secs[i] and data["vals"][i]:
            pub_vals.append(data["vals"][i])
        else:
            pub_vals.append("")
            if rolling_idx == -1 and (i == 0 or sec >= (lock_secs[i-1] + 1810)):
                rolling_idx = i
    return {"date": data["date"], "vals": pub_vals, "rolling_idx": rolling_idx, "set_v": data["set_v"], "val_v": data["val_v"], "closed": False}

FLAG = """<svg width="30" height="30" viewBox="0 0 36 36" style="border-radius:50%;border:1.5px solid #facc15;flex-shrink:0"><rect width="36" height="12" y="0" fill="#FECB00"/><rect width="36" height="12" y="12" fill="#34B233"/><rect width="36" height="12" y="24" fill="#EA2839"/><polygon points="18,6 20.9,14.8 30.2,14.8 22.7,20.2 25.5,29 18,23.6 10.5,29 13.3,20.2 5.8,14.8 15.1,14.8" fill="#FFF"/></svg>"""

CSS = """<meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no'><link rel='manifest' href='/manifest.json'><link rel='icon' href='/icon.svg'><link rel='apple-touch-icon' href='/icon.svg'><meta name='theme-color' content='#0c0a09'>
<script>document.addEventListener('touchmove',function(e){if(e.target.tagName!=='INPUT')e.preventDefault();},{passive:false});</script>
<style>*{box-sizing:border-box;-webkit-user-select:none;-moz-user-select:none;-ms-user-select:none;user-select:none;-webkit-touch-callout:none}input,textarea{-webkit-user-select:text;user-select:text;-webkit-touch-callout:default}html,body{position:fixed;inset:0;overflow-y:auto;overscroll-behavior:none;font-family:sans-serif;background:radial-gradient(circle at center,#291509 0%,#0c0a09 75%);color:#fefce8;margin:0;padding:32px 14px 20px;min-height:100vh}.wrap{width:100%;max-width:460px;margin:auto}.top{display:flex;align-items:flex-start;justify-content:space-between;padding:4px 0 6px}.brand{display:flex;align-items:center;gap:10px;padding-top:2px}.brand h1{font-size:21px;font-weight:900;background:linear-gradient(to right,#fef08a,#eab308);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0}.top-btns{display:flex;flex-direction:column;gap:6px;align-items:flex-end}.btn-h{background:#1c1917;border:1.5px solid #eab308;color:#fef08a;padding:6px 12px;border-radius:10px;text-decoration:none;font-size:12px;font-weight:bold;text-align:center;min-width:86px;cursor:pointer}.big{text-align:center;font-size:84px;font-weight:900;background:linear-gradient(to bottom,#fef08a,#f59e0b);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.05;margin:4px 0 12px}.big-cls{font-size:48px;padding:18px 0}.upd{background:rgba(28,25,23,.92);border:1.5px solid #ca8a04;border-radius:25px;padding:7px 14px;text-align:center;font-size:13px;color:#fde047;margin:0 auto 14px;max-width:350px;display:flex;align-items:center;justify-content:center;gap:7px}.dot-r{width:9px;height:9px;background:#ef4444;border-radius:50%;display:inline-block;box-shadow:0 0 8px #ef4444}.chk-g{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;background:#22c55e;color:#fff;border-radius:50%;font-size:12px;font-weight:900;box-shadow:0 0 8px #22c55e}.sv-box{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-bottom:14px}.sv-card{background:rgba(15,13,12,.9);border:1.5px solid #ca8a04;border-radius:14px;padding:10px;text-align:center}.sv-lbl{font-size:13px;color:#d6d3d1;margin-bottom:4px}.sv-num{font-size:18px;font-weight:900;color:#fff}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.slot{position:relative;overflow:hidden;background:linear-gradient(to bottom,rgba(254,203,0,.22) 0%,rgba(254,203,0,.22) 33.3%,rgba(52,178,51,.22) 33.3%,rgba(52,178,51,.22) 66.6%,rgba(234,40,57,.22) 66.6%,rgba(234,40,57,.22) 100%),#0c0a09;border:1.5px solid #ca8a04;border-radius:16px;padding:14px 10px;text-align:center}.slot::before{content:"★";position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:66px;color:rgba(255,255,255,.16);pointer-events:none}.slot>*{position:relative;z-index:1}.sv{font-size:40px;font-weight:900;color:#f59e0b;line-height:1.1;min-height:46px;display:flex;align-items:center;justify-content:center;text-shadow:0 2px 6px rgba(0,0,0,.9)}.sv-cls{font-size:22px}.sl{height:1px;background:linear-gradient(to right,transparent,#b45309,transparent);margin:7px 14px}.st{font-size:15px;color:#e7e5e4;font-weight:bold;text-shadow:0 1px 4px rgba(0,0,0,.9)}.note{margin-top:16px;text-align:center;border:1px solid #854d0e;border-radius:12px;padding:10px;font-size:14px;color:#fde047;font-weight:bold;background:rgba(20,18,16,.9)}.card{background:#181512;border:1.5px solid #ca8a04;border-radius:16px;padding:16px;margin-top:10px}.toast{background:#14532d;border:1.5px solid #22c55e;color:#bbf7d0;padding:10px;border-radius:10px;text-align:center;font-weight:bold;margin-bottom:12px;font-size:14px}input,button.adm-btn{width:100%;padding:12px;margin:6px 0;border-radius:10px;border:1px solid #a16207;font-size:16px;background:#09090b;color:#fff}button.adm-btn{background:linear-gradient(to right,#ca8a04,#facc15,#ca8a04);color:#000;font-weight:900;border:none;cursor:pointer}table{width:100%;border-collapse:collapse;margin-top:12px;text-align:center;font-size:13px}th{background:#ca8a04;color:#000;padding:8px 3px}td{border-bottom:1px solid #292524;padding:8px 3px;color:#fef9c3;font-weight:bold}</style>"""

class WebHandler(BaseHTTPRequestHandler):
    def do_HEAD(self): self.send_response(200); self.end_headers()
    def html(self, h): self.send_response(200); self.send_header("Content-type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(h.encode())
    def redir(self, u): self.send_response(302); self.send_header("Location", u); self.end_headers()

    def do_GET(self):
        u, data = urllib.parse.urlparse(self.path), load_data()
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/icon.svg":
            self.send_response(200); self.send_header("Content-type", "image/svg+xml"); self.end_headers(); self.wfile.write(b"""<svg xmlns='http://w3.org' viewBox='0 0 512 512'><rect width='512' height='512' rx='110' fill='#0c0a09'/><rect x='20' y='20' width='472' height='472' rx='95' fill='none' stroke='#facc15' stroke-width='18'/><circle cx='256' cy='165' r='85' fill='#FECB00'/><path d='M171 165a85 85 0 0 0 170 0z' fill='#EA2839'/><rect x='171' y='138' width='170' height='54' fill='#34B233'/><polygon points='256,105 270,148 315,148 279,174 292,217 256,191 220,217 233,174 197,148 242,148' fill='#FFF'/><text x='256' y='385' text-anchor='middle' font-family='sans-serif' font-weight='900' font-size='145' fill='#facc15'>2D</text></svg>"""); return
        if u.path == "/manifest.json":
            self.send_response(200); self.send_header("Content-type", "application/json"); self.end_headers(); self.wfile.write(b'{"name":"BURME LIVE 2D","short_name":"BURME 2D","start_url":"/","display":"standalone","background_color":"#0c0a09","theme_color":"#0c0a09","icons":[{"src":"/icon.svg","sizes":"512x512","type":"image/svg+xml"}]}'); return
        if u.path == "/api":

            self.send_response(200); self.send_header("Content-type", "application/json"); self.end_headers(); self.wfile.write(json.dumps(get_public_state(data)).encode()); return
        if u.path == "/save" and q.get("pw", [""])[0] == ADMIN_PASS:
            data["set_v"] = q.get("set_v", [""])[0].strip() or data["set_v"]
            data["val_v"] = q.get("val_v", [""])[0].strip() or data["val_v"]
            data["vals"] = [q.get(f"v{i}", [""])[0].strip() for i in range(6)]
            save_data(data); self.redir(f"/admin?pw={ADMIN_PASS}&ok=1"); return
        if u.path == "/history":
            pub = get_public_state(data)
            rows = ([] if pub.get("closed") else [{"date": pub["date"], "vals": pub["vals"]}]) + data["history"]
            tr = "".join([f"<tr><td style='color:#facc15'>{r['date']}</td>" + "".join([f"<td>{x or '-'}</td>" for x in r["vals"]]) + "</tr>" for r in rows])
            self.html(f"<html><head><title>History</title>{CSS}</head><body oncontextmenu='return false' onselectstart='return false' ondragstart='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>BURME LIVE 2D</h1></div><a href='/' class='btn-h'> Back</a></div><div class='card'><h3 style='margin:0 0 8px;color:#facc15;text-align:center'> ဂဏန်းမှတ်တမ်း</h3><table><tr><th>Date</th><th>11A</th><th>1P</th><th>3P</th><th>5P</th><th>7P</th><th>9P</th></tr>{tr}</table></div></div></body></html>"); return
        if u.path == "/admin":
            pw = q.get("pw", [""])[0]
            if pw != ADMIN_PASS:
                self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><h2 style='text-align:center;color:#facc15'>🔒 ADMIN LOGIN</h2><form action='/admin'><input type='password' name='pw' placeholder='Password'><button class='adm-btn'>ဝင်မည်</button></form></div></div></body></html>"); return
            msg = "<div id='tst' class='toast'> ကြိုတင်သိမ်းဆည်းပြီးပါပြီ!</div><script>setTimeout(()=>{let t=document.getElementById('tst');if(t)t.style.display='none';history.replaceState(null,'','/admin?pw="+pw+"');},1000);</script>" if q.get("ok") else ""
            cls_note = "<div style='background:#7f1d1d;border:1px solid #ef4444;color:#fecaca;padding:8px;border-radius:8px;text-align:center;margin-bottom:10px;font-size:13px'>🚫 ယနေ့ တနင်္လာနေ့ ပိတ်ရက်ဖြစ်ပါသည် (Public တွင် Close Day ပြနေပါမည်)</div>" if is_monday() else ""
            inp = "".join([f"<div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#facc15'>{TIMES[i]}</label><input name='v{i}' value='{data['vals'][i]}' placeholder='ကြိုထည့်နိုင်သည်'></div>" for i in range(6)])
            self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><div class='brand' style='justify-content:center;margin-bottom:10px'>{FLAG}<h1>ADMIN CONTROL</h1></div>{msg}{cls_note}<p style='text-align:center;color:#fde047;margin:0 0 10px;font-weight:bold'> {data['date']} (Auto History)</p><form action='/save'><input type='hidden' name='pw' value='{pw}'><div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#facc15'>SET</label><input name='set_v' value='{data['set_v']}'></div><div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#facc15'>Value</label><input name='val_v' value='{data['val_v']}'></div><div>{inp}</div><button class='adm-btn'> ကြိုတင်သိမ်းဆည်းမည်</button></form><p style='text-align:center;margin-top:14px'><a href='/' style='color:#facc15;text-decoration:none;font-weight:bold'>👁️ Public စာမျက်နှာကြည့်ရန်</a></p></div></div></body></html>"); return

        pub = get_public_state(data)
        slots = "".join([f"<div class='slot'><div class='sv' id='s{i}'>—</div><div class='sl'></div><div class='st'>{TIMES[i]}</div></div>" for i in range(6)])
        self.html(f"<html><head><title>BURME LIVE 2D</title>{CSS}</head><body oncontextmenu='return false' onselectstart='return false' ondragstart='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>BURME LIVE 2D</h1></div><div class='top-btns'><a href='/history' class='btn-h'> History</a><button class='btn-h' id='sbtn' onclick='shareApp()'>📤 မျှဝေရန်</button></div></div><div class='big' id='big'>00</div><div class='upd'>🕒 Updated = <span id='clk'></span> <span id='ind' class='dot-r'></span></div><div class='sv-box'><div class='sv-card'><div class='sv-lbl'>SET</div><div class='sv-num' id='setv'>{pub['set_v']}</div></div><div class='sv-card'><div class='sv-lbl'>Value</div><div class='sv-num' id='valv'>{pub['val_v']}</div></div></div><div class='grid'>{slots}</div><div class='note'> တနင်္လာနေ့တိုင်းပိတ်ပါသည်</div></div><script>document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('copy',e=>e.preventDefault());let sy=0;document.addEventListener('touchstart',e=>{{sy=e.touches[0].clientY;}},{{passive:true}});document.addEventListener('touchmove',e=>{{if(window.scrollY<=0&&e.touches[0].clientY>sy)e.preventDefault();}},{{passive:false}});function shareApp(){{let u=window.location.href;if(navigator.share){{navigator.share({{title:'BURME LIVE 2D',text:'BURME LIVE 2D တိုက်ရိုက်ထွက်ဂဏန်း ကြည့်ရှုရန်',url:u}}).catch(()=>{{}});}}else if(navigator.clipboard){{navigator.clipboard.writeText(u);let b=document.getElementById('sbtn');b.innerText='✅ ကူးယူပြီး';setTimeout(()=>{{b.innerText='📤 မျှဝေရန်';}},1500);}}}}let st={json.dumps(pub)},step=0;function updTime(){{let n=new Date(),mm=new Date(n.getTime()+(n.getTimezoneOffset()*60000)+(3600000*6.5));let y=mm.getFullYear(),m=String(mm.getMonth()+1).padStart(2,'0'),d=String(mm.getDate()).padStart(2,'0'),hr=mm.getHours(),mn=String(mm.getMinutes()).padStart(2,'0'),sc=String(mm.getSeconds()).padStart(2,'0'),ap=hr>=12?'pm':'am',h12=hr%12||12;document.getElementById('clk').innerText=`${{y}}/${{m}}/${{d}} ${{h12}}:${{mn}}:${{sc}} ${{ap}}`;}}function tick(){{updTime();let big=document.getElementById('big'),ind=document.getElementById('ind');if(st.closed){{big.innerText='Close Day';big.className='big big-cls';ind.className='dot-r';ind.innerText='';document.getElementById('setv').innerText='Close Day';document.getElementById('valv').innerText='Close Day';for(let i=0;i<6;i++){{let el=document.getElementById('s'+i);el.innerText='Close Day';el.className='sv sv-cls';}}setTimeout(tick,2000);return;}}big.className='big';let r=String(Math.floor(Math.random()*100)).padStart(2,'0'),lf=-1;for(let i=0;i<6;i++){{if(st.vals[i])lf=i;let el=document.getElementById('s'+i);el.className='sv';el.innerText=st.vals[i]?st.vals[i]:(i===st.rolling_idx?r:'—');}}let isFixed=(st.rolling_idx===-1&&lf!==-1);let cur=st.rolling_idx!==-1?r:(lf!==-1?st.vals[lf]:'00');big.innerText=cur;if(isFixed){{ind.className='chk-g';ind.innerText='✓';document.getElementById('setv').innerText=st.set_v;document.getElementById('valv').innerText=st.val_v;}}else{{ind.className='dot-r';ind.innerText='';document.getElementById('setv').innerText=st.set_v.slice(0,-1)+cur[0];document.getElementById('valv').innerText=st.val_v.slice(0,-1)+cur[1];}}step^=1;setTimeout(tick,step?2000:3000);}}tick();setInterval(()=>{{fetch('/api').then(r=>r.json()).then(d=>{{st=d;}}).catch(()=>{{}});}},1500);</script></body></html>")

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), WebHandler).serve_forever()
