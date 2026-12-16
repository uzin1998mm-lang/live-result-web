import os, json, time, urllib.parse
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler

ADMIN_PASS = "548513"
DATA_FILE = "burme_2d_v2.json"
TIMES = ["11:00 AM", "1:00 PM", "3:00 PM", "5:00 PM", "7:00 PM", "9:00 PM"]
MM_TZ = timezone(timedelta(hours=6, minutes=30))

def today_str(): return datetime.now(MM_TZ).strftime("%Y/%m/%d")

def load_data():
    if not os.path.exists(DATA_FILE):
        d = {"date": today_str(), "vals": [""]*6, "fixed_ts": [0]*6, "force_next": False, "history": []}
        save_data(d); return d
    with open(DATA_FILE, "r") as f:
        d = json.load(f); d.setdefault("fixed_ts", [0]*6); d.setdefault("force_next", False); d.setdefault("history", []); return d

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

FLAG = """<svg width="30" height="30" viewBox="0 0 36 36" style="border-radius:50%;border:1.5px solid #facc15;flex-shrink:0"><rect width="36" height="12" y="0" fill="#FECB00"/><rect width="36" height="12" y="12" fill="#34B233"/><rect width="36" height="12" y="24" fill="#EA2839"/><polygon points="18,6 20.9,14.8 30.2,14.8 22.7,20.2 25.5,29 18,23.6 10.5,29 13.3,20.2 5.8,14.8 15.1,14.8" fill="#FFF"/></svg>"""

CSS = """<meta name='viewport' content='width=device-width,initial-scale=1'><style>*{box-sizing:border-box}body{font-family:sans-serif;background:radial-gradient(circle at center,#291509 0%,#0c0a09 75%);color:#fefce8;margin:0;padding:14px;min-height:100vh}.wrap{width:100%;max-width:460px;margin:auto}.top{display:flex;align-items:center;justify-content:space-between;padding:4px 0 10px}.brand{display:flex;align-items:center;gap:10px}.brand h1{font-size:21px;font-weight:900;background:linear-gradient(to right,#fef08a,#eab308);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0}.btn-h{background:#1c1917;border:1.5px solid #eab308;color:#fef08a;padding:7px 12px;border-radius:10px;text-decoration:none;font-size:13px;font-weight:bold}.big{text-align:center;font-size:96px;font-weight:900;background:linear-gradient(to bottom,#fef08a,#f59e0b);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.05;margin:14px 0 22px}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.slot{background:rgba(15,13,12,.88);border:1.5px solid #ca8a04;border-radius:16px;padding:16px 10px;text-align:center}.sv{font-size:44px;font-weight:900;color:#f59e0b;line-height:1.1;min-height:48px}.sl{height:1px;background:linear-gradient(to right,transparent,#b45309,transparent);margin:8px 14px}.st{font-size:16px;color:#e7e5e4;font-weight:bold}.card{background:#181512;border:1.5px solid #ca8a04;border-radius:16px;padding:16px;margin-top:10px}input,button{width:100%;padding:12px;margin:6px 0;border-radius:10px;border:1px solid #a16207;font-size:16px;background:#09090b;color:#fff}button{background:linear-gradient(to right,#ca8a04,#facc15,#ca8a04);color:#000;font-weight:900;border:none;cursor:pointer}.sec{background:#292524;color:#fde047;border:1px solid #ca8a04}table{width:100%;border-collapse:collapse;margin-top:12px;text-align:center;font-size:13px}th{background:#ca8a04;color:#000;padding:8px 3px}td{border-bottom:1px solid #292524;padding:8px 3px;color:#fef9c3;font-weight:bold}</style>"""

class WebHandler(BaseHTTPRequestHandler):
    def do_HEAD(self): self.send_response(200); self.end_headers()
    def html(self, h): self.send_response(200); self.send_header("Content-type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(h.encode())
    def redir(self, u): self.send_response(302); self.send_header("Location", u); self.end_headers()

    def do_GET(self):
        u, data = urllib.parse.urlparse(self.path), load_data()
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/api":
            self.send_response(200); self.send_header("Content-type", "application/json"); self.end_headers(); self.wfile.write(json.dumps({**data, "now_ts": int(time.time())}).encode()); return
        if u.path == "/save" and q.get("pw", [""])[0] == ADMIN_PASS:
            nv, ts = [q.get(f"v{i}", [""])[0].strip() for i in range(6)], int(time.time())
            data["date"] = q.get("date", [""])[0].strip() or data["date"]
            data["fixed_ts"] = [ts if (nv[i] and nv[i] != data["vals"][i]) else (data["fixed_ts"][i] or ts if nv[i] else 0) for i in range(6)]
            data["vals"], data["force_next"] = nv, False; save_data(data); self.redir(f"/admin?pw={ADMIN_PASS}"); return
        if u.path == "/next" and q.get("pw", [""])[0] == ADMIN_PASS:
            data["force_next"] = True; save_data(data); self.redir(f"/admin?pw={ADMIN_PASS}"); return
        if u.path == "/newday" and q.get("pw", [""])[0] == ADMIN_PASS:
            if any(data["vals"]): data["history"] = ([{"date": data["date"], "vals": data["vals"]}] + data["history"])[:60]
            data["date"], data["vals"], data["fixed_ts"], data["force_next"] = today_str(), [""]*6, [0]*6, False; save_data(data); self.redir(f"/admin?pw={ADMIN_PASS}"); return
        if u.path == "/history":
            tr = "".join([f"<tr><td style='color:#facc15'>{r['date']}</td>" + "".join([f"<td>{x or '-'}</td>" for x in r["vals"]]) + "</tr>" for r in [{"date": data["date"], "vals": data["vals"]}] + data["history"]])
            self.html(f"<html><head><title>History</title>{CSS}</head><body><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>BURME LIVE 2D</h1></div><a href='/' class='btn-h'>⬅️ Back</a></div><div class='card'><h3 style='margin:0 0 8px;color:#facc15;text-align:center'>📅 ဂဏန်းမှတ်တမ်း</h3><table><tr><th>Date</th><th>11A</th><th>1P</th><th>3P</th><th>5P</th><th>7P</th><th>9P</th></tr>{tr}</table></div></div></body></html>"); return
        if u.path == "/admin":
            pw = q.get("pw", [""])[0]
            if pw != ADMIN_PASS:
                self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><h2 style='text-align:center;color:#facc15'>🔒 ADMIN LOGIN</h2><form action='/admin'><input type='password' name='pw' placeholder='Password'><button>ဝင်မည်</button></form></div></div></body></html>"); return
            inp = "".join([f"<div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#facc15'>{TIMES[i]}</label><input name='v{i}' value='{data['vals'][i]}' placeholder='မထွက်သေး'></div>" for i in range(6)])
            self.html(f"<html><head>{CSS}</head><body><div class='wrap'><div class='card'><div class='brand' style='justify-content:center;margin-bottom:12px'>{FLAG}<h1>ADMIN CONTROL</h1></div><form action='/save'><input type='hidden' name='pw' value='{pw}'><input name='date' value='{data['date']}' required><div>{inp}</div><button>✅ Public သို့ တင်မည်</button></form><form action='/next'><input type='hidden' name='pw' value='{pw}'><button class='sec'>▶️ နောက်တစ်ကွက် စပြေးမည်</button></form><form action='/newday'><input type='hidden' name='pw' value='{pw}'><button class='sec'>🗂️ History သိမ်းပြီး နေ့သစ်စမည်</button></form><p style='text-align:center;margin-top:12px'><a href='/' style='color:#facc15;text-decoration:none;font-weight:bold'>👁️ Public စာမျက်နှာကြည့်ရန်</a></p></div></div></body></html>"); return

        slots = "".join([f"<div class='slot'><div class='sv' id='s{i}'>—</div><div class='sl'></div><div class='st'>{TIMES[i]}</div></div>" for i in range(6)])
        self.html(f"<html><head><title>BURME LIVE 2D</title>{CSS}</head><body><div class='wrap'><div class='top'><div class='brand'>{FLAG}<h1>BURME LIVE 2D</h1></div><a href='/history' class='btn-h'>📅 History</a></div><div class='big' id='big'>00</div><div class='grid'>{slots}</div></div><script>let st={json.dumps(data)},off=0;function tick(){{let fe=st.vals.findIndex(v=>!v),lf=-1;for(let i=5;i>=0;i--)if(st.vals[i]){{lf=i;break;}}let ri=-1;if(fe===0)ri=0;else if(fe>0){{if(st.force_next||((Math.floor(Date.now()/1000)+off)-(st.fixed_ts[lf]||0))>=1800)ri=fe;}}let r=String(Math.floor(Math.random()*100)).padStart(2,'0');for(let i=0;i<6;i++)document.getElementById('s'+i).innerText=st.vals[i]?st.vals[i]:(i===ri?r:'—');document.getElementById('big').innerText=ri!==-1?r:(lf!==-1?st.vals[lf]:'00');}}tick();setInterval(tick,1000);setInterval(()=>{{fetch('/api').then(r=>r.json()).then(d=>{{off=d.now_ts-Math.floor(Date.now()/1000);st=d;}}).catch(()=>{{}});}},3000);</script></body></html>")

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), WebHandler).serve_forever()
