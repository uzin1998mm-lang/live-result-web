import os, json, time, base64, urllib.parse, urllib.request
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler

ADMIN_PASS = "548513"
APP_NAME = "UAE 2D"
DATA_FILE = "burme_2d_v5.json"
GH_TOKEN = os.environ.get("GH_TOKEN", "")
GH_REPO = "uzin1998mm-lang/live-result-web"
TIMES = ("9:30 AM", "11:30 AM", "1:30 PM", "3:30 PM", "5:30 PM", "7:30 PM")
MM_TZ = timezone(timedelta(hours=6, minutes=30))

def today_str(): return datetime.now(MM_TZ).strftime("%Y/%m/%d")
def is_monday(): return datetime.now(MM_TZ).weekday() == 4

def gh_req(fn, method="GET", body=None):
    if not GH_TOKEN: return None
    req = urllib.request.Request("https://" + "api." + f"github.com/repos/{GH_REPO}/contents/{fn}", data=json.dumps(body).encode() if body else None, headers={"Authorization": f"token {GH_TOKEN}", "Accept": "application/vnd.github.v3+json", "Content-Type": "application/json"}, method=method)

    try:
        with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read().decode())
    except Exception: return None

def load_data():
    td = today_str()
    if not os.path.exists(DATA_FILE):
        if res := gh_req(DATA_FILE):
            d = json.loads(base64.b64decode(res["content"]).decode())
            with open(DATA_FILE, "w") as f: json.dump(d, f)
        else:
            d = {"date": td, "vals": ["", "", "", "", "", ""], "set_v": "1147.47", "val_v": "13864.86", "history": []}
            save_data(d); return d
    else:
        with open(DATA_FILE, "r") as f: d = json.load(f)
    d.setdefault("history", []); d.setdefault("set_v", "1147.47"); d.setdefault("val_v", "13864.86")
    if d.get("date") != td:
        if any(d.get("vals", [])): d["history"] = ([{"date": d["date"], "vals": d["vals"]}] + d["history"])[:60]
        d["date"], d["vals"] = td, ["", "", "", "", "", ""]; save_data(d)
    return d

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)
    if GH_TOKEN:
        res = gh_req(DATA_FILE)
        body = {"message": "save data", "content": base64.b64encode(json.dumps(d).encode()).decode()}
        if res and "sha" in res: body["sha"] = res["sha"]
        gh_req(DATA_FILE, "PUT", body)


def get_public_state(data):
    if is_monday():
        return {"date": data["date"], "vals": ["Close Day"]*6, "rolling_idx": -1, "set_v": "Close Day", "val_v": "Close Day", "closed": True}
    now = datetime.now(MM_TZ); sec = now.hour * 3600 + now.minute * 60 + now.second
    lock_secs = (34190, 41390, 48590, 55790, 62990, 70190)

    pub_vals, rolling_idx = [], -1
    for i in range(6):
        if sec >= lock_secs[i] and data["vals"][i]: pub_vals.append(data["vals"][i])
        else:
            pub_vals.append("")
            if rolling_idx == -1 and (i == 0 or sec >= (lock_secs[i-1] + 1810)): rolling_idx = i
    return {"date": data["date"], "vals": pub_vals, "rolling_idx": rolling_idx, "set_v": data["set_v"], "val_v": data["val_v"], "closed": False}

FLAG = """<svg width="30" height="30" viewBox="0 0 36 36" style="border-radius:50%;border:1.5px solid #ffffff;flex-shrink:0"><rect width="10" height="36" x="0" fill="#EF2B2D"/><rect width="26" height="12" x="10" y="0" fill="#00732F"/><rect width="26" height="12" x="10" y="12" fill="#FFFFFF"/><rect width="26" height="12" x="10" y="24" fill="#000000"/></svg>"""

CSS = """<meta name='viewport' content='width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no'><style>*{box-sizing:border-box;-webkit-user-select:none;user-select:none}input{-webkit-user-select:text;user-select:text}html,body{position:fixed;inset:0;overflow-y:auto;overscroll-behavior:none;font-family:sans-serif;background:url('/bg.jpg') center/cover no-repeat fixed,#fff;color:#0f172a;margin:0;padding:32px 14px 20px;min-height:100vh}.wrap{width:100%;max-width:460px;margin:auto}.top{display:flex;align-items:flex-start;justify-content:space-between;padding:4px 0 6px}.brand{display:flex;align-items:center;gap:10px;padding-top:2px}.brand h1{font-size:22px;font-weight:900;color:#ffffff;-webkit-text-stroke:1.4px #09090b;paint-order:stroke fill;text-shadow:0 2px 6px rgba(0,0,0,.6);margin:0}.top-btns{display:flex;flex-direction:column;gap:6px;align-items:flex-end}.btn-h{background:rgba(9,9,11,.85);border:1.5px solid #ffffff;color:#ffffff;padding:6px 12px;border-radius:10px;text-decoration:none;font-size:12px;font-weight:bold;text-align:center;min-width:86px;cursor:pointer}.big{text-align:center;font-size:90px;font-weight:900;color:#fde047;-webkit-text-stroke:2.2px #09090b;paint-order:stroke fill;text-shadow:0 4px 12px rgba(0,0,0,.6);line-height:1.05;margin:4px 0 12px}.big-cls{font-size:46px;padding:18px 0}.upd{background:rgba(9,9,11,.88);border:1.5px solid #ffffff;border-radius:25px;padding:7px 14px;text-align:center;font-size:13px;color:#ffffff;margin:0 auto 14px;max-width:350px;display:flex;align-items:center;justify-content:center;gap:7px}.dot-r{width:9px;height:9px;background:#ef2b2d;border-radius:50%;display:inline-block}.chk-g{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;background:#00732f;color:#fff;border-radius:50%;font-size:12px;font-weight:900}.sv-box{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-bottom:14px}.sv-card{background:rgba(9,9,11,.85);border:1.5px solid #ffffff;border-radius:14px;padding:10px;text-align:center}.sv-lbl{font-size:13px;color:#a7f3d0;font-weight:bold;margin-bottom:4px}.sv-num{font-size:18px;font-weight:900;color:#ffffff}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.slot{background:rgba(9,9,11,.84);border:1.5px solid #ffffff;border-radius:16px;padding:14px 10px;text-align:center}.sv{font-size:42px;font-weight:900;color:#fde047;-webkit-text-stroke:1px #09090b;paint-order:stroke fill;line-height:1.1;min-height:46px;display:flex;align-items:center;justify-content:center}.sv-cls{font-size:22px}.sl{height:1px;background:rgba(255,255,255,.35);margin:7px 14px}.st{font-size:15px;color:#ffffff;font-weight:900}.note{margin-top:16px;text-align:center;border:1.5px solid #ffffff;border-radius:12px;padding:10px;font-size:14px;color:#ffffff;font-weight:bold;background:rgba(9,9,11,.88)}.card{background:rgba(9,9,11,.94);border:1.5px solid #ffffff;border-radius:16px;padding:16px;margin-top:10px;color:#fff}.toast{background:#064e3b;border:1.5px solid #10b981;color:#bbf7d0;padding:10px;border-radius:10px;text-align:center;font-weight:bold;margin-bottom:12px;font-size:14px}input,button.adm-btn{width:100%;padding:12px;margin:6px 0;border-radius:10px;border:1.5px solid #ffffff;font-size:16px;background:#18181b;color:#fff}button.adm-btn{background:linear-gradient(90deg,#ef2b2d,#00732f);color:#fff;font-weight:900;border:none;cursor:pointer}table{width:100%;border-collapse:collapse;margin-top:12px;text-align:center;font-size:13px}th{background:#00732f;color:#fff;padding:8px 3px}td{border-bottom:1px solid #27272a;padding:8px 3px;color:#f8fafc;font-weight:bold}</style><script>document.addEventListener('touchmove',function(e){if(e.target.tagName!=='INPUT'&&!e.target.closest('.scroll-ok'))e.preventDefault();},{passive:false});</script>"""

class WebHandler(BaseHTTPRequestHandler):
    def do_HEAD(self): self.send_response(200); self.end_headers()
    def html(self, h): self.send_response(200); self.send_header("Content-type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(h.encode())
    def redir(self, u): self.send_response(302); self.send_header("Location", u); self.end_headers()

    def do_GET(self):
        u, data = urllib.parse.urlparse(self.path), load_data()
        q = urllib.parse.parse_qs(u.query)

        if u.path == "/bg.jpg":
            imgs = [f for f in os.listdir(".") if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
            if imgs: self.send_response(200); self.send_header("Content-type", "image/jpeg"); self.end_headers(); self.wfile.write(open(imgs[0], "rb").read()); return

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
            tr = "".join([f"<tr><td style='color:#4ade80'>{r['date']}</td>" + "".join([f"<td>{x or '-'}</td>" for x in r["vals"]]) + "</tr>" for r in rows])
            self.html(f"<html><head><title>History - {APP_NAME}</title>{CSS}</head><body class='scroll-ok' oncontextmenu='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>{APP_NAME}</h1></div><a href='/' class='btn-h'>⬅️ Back</a></div><div class='card'><h3 style='margin:0 0 8px;color:#4ade80;text-align:center'>📅 ဂဏန်းမှတ်တမ်း</h3><table><tr><th>Date</th><th>11A</th><th>1P</th><th>3P</th><th>5P</th><th>7P</th><th>9P</th></tr>{tr}</table></div></div></body></html>"); return
        if u.path == "/admin":
            pw = q.get("pw", [""])[0]
            if pw != ADMIN_PASS:
                self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><h2 style='text-align:center;color:#4ade80'>🔒 ADMIN LOGIN</h2><form action='/admin'><input type='password' name='pw' placeholder='Password'><button class='adm-btn'>ဝင်မည်</button></form></div></div></body></html>"); return
            msg = "<div id='tst' class='toast'>✅ ကြိုတင်သိမ်းဆည်းပြီးပါပြီ!</div><script>setTimeout(()=>{{let t=document.getElementById('tst');if(t)t.style.display='none';history.replaceState(null,'','/admin?pw="+pw+"');}},1000);</script>" if q.get("ok") else ""
            cls_note = "<div style='background:#7f1d1d;border:1px solid #ef4444;color:#fecaca;padding:8px;border-radius:8px;text-align:center;margin-bottom:10px;font-size:13px'>🚫 ယနေ့ သောကြာနေ့ ပိတ်ရက်ဖြစ်ပါသည်</div>" if is_monday() else ""
            inp = "".join([f"<div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#4ade80'>{TIMES[i]}</label><input name='v{i}' value='{data['vals'][i]}' placeholder='ကြိုထည့်နိုင်သည်'></div>" for i in range(6)])
            self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><div class='brand' style='justify-content:center;margin-bottom:10px'>{FLAG}<h1 style='color:#fff;-webkit-text-fill-color:#fff'>{APP_NAME}</h1></div>{msg}{cls_note}<p style='text-align:center;color:#4ade80;margin:0 0 10px;font-weight:bold'>📅 {data['date']} (Auto History)</p><form action='/save'><input type='hidden' name='pw' value='{pw}'><div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#4ade80'>SET</label><input name='set_v' value='{data['set_v']}'></div><div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#4ade80'>Value</label><input name='val_v' value='{data['val_v']}'></div><div>{inp}</div><button class='adm-btn'>✅ ကြိုတင်သိမ်းဆည်းမည်</button></form><p style='text-align:center;margin-top:14px'><a href='/' style='color:#4ade80;text-decoration:none;font-weight:bold'>👁️ Public စာမျက်နှာကြည့်ရန်</a></p></div></div></body></html>"); return

        pub = get_public_state(data)
        slots = "".join([f"<div class='slot'><div class='sv' id='s{i}'>—</div><div class='sl'></div><div class='st'>{TIMES[i]}</div></div>" for i in range(6)])
        self.html(f"<html><head><title>{APP_NAME}</title>{CSS}</head><body oncontextmenu='return false' onselectstart='return false' ondragstart='return false'><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>{APP_NAME}</h1></div><div class='top-btns'><a href='/history' class='btn-h'>📅 History</a><button class='btn-h' id='sbtn' onclick='shareApp()'>📤 မျှဝေရန်</button></div></div><div class='big' id='big'>00</div><div class='upd'>🕒 Updated = <span id='clk'></span> <span id='ind' class='dot-r'></span></div><div class='sv-box'><div class='sv-card'><div class='sv-lbl'>SET</div><div class='sv-num' id='setv'>1147.47</div></div><div class='sv-card'><div class='sv-lbl'>Value</div><div class='sv-num' id='valv'>13864.86</div></div></div><div class='grid'>{slots}</div><div class='note'>📅 သောကြာနေ့တိုင်းပိတ်ပါသည်</div></div><script>document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('copy',e=>e.preventDefault());function shareApp(){{let u=window.location.href;if(navigator.share)navigator.share({{title:'{APP_NAME}',url:u}}).catch(()=>{{}});else if(navigator.clipboard){{navigator.clipboard.writeText(u);let b=document.getElementById('sbtn');b.innerText='✅ Copied';setTimeout(()=>b.innerText='📤 မျှဝေရန်',1500);}}}}let st={json.dumps(pub)},step=0,fSet='1147.47',fVal='13864.86';function rnd(n){{let s='';for(let i=0;i<n;i++)s+=Math.floor(Math.random()*10);return s;}}function updTime(){{let n=new Date(),mm=new Date(n.getTime()+(n.getTimezoneOffset()*60000)+(3600000*6.5));let y=mm.getFullYear(),m=String(mm.getMonth()+1).padStart(2,'0'),d=String(mm.getDate()).padStart(2,'0'),hr=mm.getHours(),mn=String(mm.getMinutes()).padStart(2,'0'),sc=String(mm.getSeconds()).padStart(2,'0'),ap=hr>=12?'pm':'am',h12=hr%12||12;document.getElementById('clk').innerText=`${{y}}/${{m}}/${{d}} ${{h12}}:${{mn}}:${{sc}} ${{ap}}`;}}function tick(){{updTime();let big=document.getElementById('big'),ind=document.getElementById('ind');if(st.closed){{big.innerText='Close Day';big.className='big big-cls';ind.className='dot-r';ind.innerText='';document.getElementById('setv').innerText='Close Day';document.getElementById('valv').innerText='Close Day';for(let i=0;i<6;i++){{let el=document.getElementById('s'+i);el.innerText='Close Day';el.className='sv sv-cls';}}setTimeout(tick,2000);return;}}big.className='big';let r=String(Math.floor(Math.random()*100)).padStart(2,'0'),lf=-1;for(let i=0;i<6;i++){{if(st.vals[i])lf=i;let el=document.getElementById('s'+i);el.className='sv';el.innerText=st.vals[i]?st.vals[i]:(i===st.rolling_idx?r:'—');}}let isFixed=(st.rolling_idx===-1&&lf!==-1);let cur=st.rolling_idx!==-1?r:(lf!==-1?st.vals[lf]:'00');big.innerText=cur;if(isFixed){{ind.className='chk-g';ind.innerText='✓';document.getElementById('setv').innerText=fSet.slice(0,-1)+cur[0];document.getElementById('valv').innerText=fVal.slice(0,-1)+cur[1];}}else{{ind.className='dot-r';ind.innerText='';fSet=(10+Math.floor(Math.random()*2))+rnd(2)+'.'+Math.floor(Math.random()*10)+cur[0];fVal=(12+Math.floor(Math.random()*4))+rnd(3)+'.'+Math.floor(Math.random()*10)+cur[1];document.getElementById('setv').innerText=fSet;document.getElementById('valv').innerText=fVal;}}step^=1;setTimeout(tick,step?2000:3000);}}tick();setInterval(()=>{{fetch('/api').then(r=>r.json()).then(d=>{{st=d;}}).catch(()=>{{}});}},1500);</script></body></html>")

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), WebHandler).serve_forever()
