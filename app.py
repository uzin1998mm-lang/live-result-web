import os, json, urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

ADMIN_PASS = "548513"  # သင်ကြိုက်နှစ်သက်ရာ Admin Password ပြောင်းထည့်ပါ
DATA_FILE = "public_results.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        d = [{"date": "16.12.2026", "vals": ["18", "83", "56", "00", "91", "22"]}]
        save_data(d); return d
    with open(DATA_FILE, "r") as f: return json.load(f)

def save_data(d):
    with open(DATA_FILE, "w") as f: json.dump(d, f)

STYLE = """<meta name='viewport' content='width=device-width,initial-scale=1'>
<style>body{font-family:sans-serif;background:#0f172a;color:#fff;margin:0;padding:16px}
.box{max-width:520px;margin:auto;background:#1e293b;padding:18px;border-radius:14px;box-shadow:0 4px 15px rgba(0,0,0,.4)}
h1{text-align:center;color:#f97316;font-size:22px;margin-top:0}
table{width:100%;border-collapse:collapse;margin-top:12px;text-align:center}
th{background:#f97316;color:#000;padding:10px 4px;font-size:14px}
td{border:1px solid #334155;padding:10px 4px;font-size:16px;font-weight:bold}
tr:nth-child(even){background:#162032}
input,button{width:100%;padding:12px;margin:6px 0;border-radius:8px;border:none;font-size:16px;box-sizing:border-box}
button{background:#f97316;color:#000;font-weight:bold;cursor:pointer}
.del{color:#f87171;text-decoration:none;font-size:13px}</style>"""

class WebHandler(BaseHTTPRequestHandler):
    def do_HEAD(self): self.send_response(200); self.end_headers()
    def send_html(self, html):
        self.send_response(200); self.send_header("Content-type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(html.encode())

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        rows = load_data()

        if u.path == "/add" and q.get("pw", [""])[0] == ADMIN_PASS:
            dt = q.get("date", [""])[0].strip()
            v = [q.get(f"v{i}", [""])[0].strip() for i in range(6)]
            if dt:
                found = next((r for r in rows if r["date"] == dt), None)
                if found: found["vals"] = v
                else: rows.insert(0, {"date": dt, "vals": v})
                save_data(rows)
            self.send_response(302); self.send_header("Location", f"/admin?pw={ADMIN_PASS}"); self.end_headers(); return

        if u.path == "/del" and q.get("pw", [""])[0] == ADMIN_PASS:
            dt = q.get("date", [""])[0]
            rows = [r for r in rows if r["date"] != dt]; save_data(rows)
            self.send_response(302); self.send_header("Location", f"/admin?pw={ADMIN_PASS}"); self.end_headers(); return

        if u.path == "/admin":
            pw = q.get("pw", [""])[0]
            if pw != ADMIN_PASS:
                self.send_html(f"<html><head>{STYLE}</head><body><div class='box'><h1>🔒 Admin Login</h1><form action='/admin'><input type='password' name='pw' placeholder='Password ရိုက်ထည့်ပါ'><button>ဝင်မည်</button></form></div></body></html>")
                return
            tr = "".join([f"<tr><td>{r['date']}</td>" + "".join([f"<td>{x}</td>" for x in r["vals"]]) + f"<td><a class='del' href='/del?pw={pw}&date={r['date']}'>ဖျက်</a></td></tr>" for r in rows])
            inputs = "".join([f"<input name='v{i}' placeholder='{t} ဂဏန်း' style='width:31%;margin:1%'>" for i, t in enumerate(["5PM", "6PM", "7PM", "8PM", "9PM", "10PM"])])
            self.send_html(f"""<html><head>{STYLE}</head><body><div class='box'><h1>⚙️ ဂဏန်းအသစ်ထည့်ရန်</h1>
            <form action='/add'><input type='hidden' name='pw' value='{pw}'><input name='date' placeholder='ရက်စွဲ (ဥပမာ 16.12.2026)' required>
            <div>{inputs}</div><button>Public သို့ တင်မည်</button></form>
            <table><tr><th>Date</th><th>5P</th><th>6P</th><th>7P</th><th>8P</th><th>9P</th><th>10P</th><th></th></tr>{tr}</table>
            <p style='text-align:center'><a href='/' style='color:#60a5fa'>👁️ Public စာမျက်နှာကြည့်ရန်</a></p></div></body></html>""")
            return

        # Public View (/)
        tr = "".join([f"<tr><td>{r['date']}</td>" + "".join([f"<td>{x or '-'}</td>" for x in r["vals"]]) + "</tr>" for r in rows])
        self.send_html(f"""<html><head><title>Live 2D Results</title>{STYLE}</head><body><div class='box'>
        <h1>📅 LIVE 2D RESULTS</h1>
        <table><tr><th>Date</th><th>5PM</th><th>6PM</th><th>7PM</th><th>8PM</th><th>9PM</th><th>10PM</th></tr>{tr}</table>
        </div></body></html>""")

if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), WebHandler).serve_forever()
