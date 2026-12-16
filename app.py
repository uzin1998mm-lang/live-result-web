import os, json, urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

ADMIN_PASS = "548513"
DATA_FILE = "burme_2d.json"
TIMES = ["11:00 AM", "1:00 PM", "3:00 PM", "5:00 PM", "7:00 PM", "9:00 PM"]

def load_data():
    if not os.path.exists(DATA_FILE):
        d = {"date": "16.12.2026", "vals": ["", "", "", "", "", ""]}
        save_data(d); return d
    with open(DATA_FILE, "r") as f: return json.load(f)

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

FLAG_SVG = """<svg width="30" height="30" viewBox="0 0 36 36" style="border-radius:50%;border:1.5px solid #facc15;vertical-align:middle;box-shadow:0 0 8px rgba(250,204,21,.5)">
<rect width="36" height="12" y="0" fill="#FECB00"/><rect width="36" height="12" y="12" fill="#34B233"/><rect width="36" height="12" y="24" fill="#EA2839"/>
<polygon points="18,6 20.9,14.8 30.2,14.8 22.7,20.2 25.5,29 18,23.6 10.5,29 13.3,20.2 5.8,14.8 15.1,14.8" fill="#FFF"/></svg>"""

STYLE = """<meta name='viewport' content='width=device-width,initial-scale=1'>
<style>
*{box-sizing:border-box}
body{font-family:sans-serif;background:radial-gradient(circle at top,#1c1917,#09090b);color:#fefce8;margin:0;padding:14px;min-height:100vh;display:flex;align-items:center;justify-content:center}
.wrap{width:100%;max-width:480px;margin:auto}
.hdr{display:flex;align-items:center;justify-content:center;gap:10px;margin-bottom:4px}
h1{background:linear-gradient(to right,#bf953f,#fcf6ba,#b38728,#fbf5b7,#aa771c);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-size:24px;font-weight:900;letter-spacing:1px;margin:0}
.sub{text-align:center;color:#d4af37;font-size:12px;letter-spacing:2.5px;margin-bottom:16px;font-weight:bold}
.card{background:linear-gradient(145deg,#1c1917,#121110);border:2px solid #d4af37;border-radius:20px;padding:18px 14px;box-shadow:0 10px 35px rgba(212,175,55,.22)}
.date-bar{text-align:center;color:#facc15;font-size:20px;font-weight:900;margin-bottom:16px;letter-spacing:1px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.slot{background:#0c0a09;border:1.5px solid #b45309;border-radius:14px;padding:18px 6px;text-align:center;box-shadow:inset 0 0 12px rgba(212,175,55,.08)}
.slot-t{font-size:13px;color:#eab308;font-weight:bold;margin-bottom:8px}
.slot-v{font-size:38px;font-weight:900;background:linear-gradient(to bottom,#fef08a,#eab308);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.1}
.rolling{opacity:0.85}
.footer{margin-top:16px;text-align:center;border:1px solid #854d0e;border-radius:10px;padding:8px;font-size:11px;color:#fde047;letter-spacing:1px;background:#141210}
input,button{width:100%;padding:12px;margin:6px 0;border-radius:10px;border:1px solid #a16207;font-size:16px;background:#09090b;color:#fff}
button{background:linear-gradient(to right,#ca8a04,#facc15,#ca8a04);color:#000;font-weight:900;border:none;cursor:pointer;margin-top:10px}
</style>"""

class WebHandler(BaseHTTPRequestHandler):
    def do_HEAD(self): self.send_response(200); self.end_headers()
    def send_html(self, html):
        self.send_response(200); self.send_header("Content-type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(html.encode())

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        data = load_data()

        if u.path == "/api":
            self.send_response(200); self.send_header("Content-type", "application/json"); self.end_headers(); self.wfile.write(json.dumps(data).encode()); return

        if u.path == "/save" and q.get("pw", [""])[0] == ADMIN_PASS:
            dt = q.get("date", [""])[0].strip() or data["date"]
            v = [q.get(f"v{i}", [""])[0].strip() for i in range(6)]
            save_data({"date": dt, "vals": v})
            self.send_response(302); self.send_header("Location", f"/admin?pw={ADMIN_PASS}"); self.end_headers(); return

        if u.path == "/admin":
            pw = q.get("pw", [""])[0]
            if pw != ADMIN_PASS:
                self.send_html(f"<html><head>{STYLE}</head><body><div class='wrap'><div class='card'><div class='hdr'><h1>🔒 ADMIN LOGIN</h1></div><form action='/admin'><input type='password' name='pw' placeholder='Password ရိုက်ထည့်ပါ'><button>ဝင်မည်</button></form></div></div></body></html>")
                return
            inputs = "".join([f"<div style='width:48%;display:inline-block;margin:1%'><label style='font-size:12px;color:#facc15'>{TIMES[i]}</label><input name='v{i}' value='{data['vals'][i]}' placeholder='Auto ပြေးမည်'></div>" for i in range(6)])
            self.send_html(f"""<html><head>{STYLE}</head><body><div class='wrap'><div class='card'>
            <div class='hdr'>{FLAG_SVG}<h1>BURME LIVE 2D</h1>{FLAG_SVG}</div><div class='sub'>ADMIN CONTROL</div>
            <form action='/save'><input type='hidden' name='pw' value='{pw}'>
            <label style='font-size:12px;color:#facc15'>📅 ရက်စွဲ (Date)</label>
            <input name='date' value='{data["date"]}' required>
            <div>{inputs}</div>
            <p style='font-size:12px;color:#a8a29e;margin:6px 0'>* ဂဏန်းအလွတ်ထားသော အကွက်များတွင် ၁ စက္ကန့်တစ်ခါ Auto ပြေးနေပါမည်။</p>
            <button>Public သို့ တင်မည်</button></form>
            <p style='text-align:center;margin-top:14px'><a href='/' style='color:#facc15;text-decoration:none;font-weight:bold'>👁️ Public စာမျက်နှာကြည့်ရန်</a></p>
            </div></div></body></html>""")
            return

        # Public View (/)
        slots = "".join([f"<div class='slot'><div class='slot-t'>{TIMES[i]}</div><div class='slot-v' id='v{i}' data-fixed='{data['vals'][i]}'>{data['vals'][i] or '00'}</div></div>" for i in range(6)])
        self.send_html(f"""<html><head><title>BURME LIVE 2D</title>{STYLE}</head><body><div class='wrap'>
        <div class='hdr'>{FLAG_SVG}<h1>BURME LIVE 2D</h1>{FLAG_SVG}</div>
        <div class='sub'>OFFICIAL LIVE RESULTS</div>
        <div class='card'>
            <div class='date-bar' id='dt'>📅 {data['date']}</div>
            <div class='grid'>{slots}</div>
        </div>
        <div class='footer'>✦ LIVE RESULTS UPDATED REAL-TIME ✦</div>
        </div>
        <script>
        setInterval(()=>{{
            for(let i=0;i<6;i++){{
                let el=document.getElementById('v'+i);
                if(!el.dataset.fixed){{
                    el.innerText=String(Math.floor(Math.random()*100)).padStart(2,'0');
                }}
            }}
        }},1000);
        setInterval(()=>{{
            fetch('/api').then(r=>r.json()).then(d=>{{
                document.getElementById('dt').innerText='📅 '+d.date;
                for(let i=0;i<6;i++){{
                    let el=document.getElementById('v'+i);
                    el.dataset.fixed=d.vals[i];
                    if(d.vals[i]) el.innerText=d.vals[i];
                }}
            }}).catch(()=>{{}});
        }},5000);
        </script></body></html>""")

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), WebHandler).serve_forever()
