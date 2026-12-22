import os, re, json, asyncio, threading, urllib.request
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID, API_HASH = 32700910, "b87d032da685a7edd772ae5aa790d152"
SESSION_1 = "1BVtsOLcBu5i5eNgtDtitVaEl-SOZiGz-Elm_RaJASDcYlFdL3uleEx6h9Rc05lU4vtOBljwfAmoocCGLzEXoja1DRojf0d_CEnczB_28tMrt-RVybGEj5Rlp9_qUr1KSlT1VnFIWS5_FdxzGRBCrdJU0SUzIv1jdhTdx2Zp84E086Wdch4J_I48oRV-Xijv9sq5oBlHiytFf5HJexqfmHljmZmoA-eNhgEfN9Kiiq6euRynPiPxXZnSKabVXwiNMbdDc6RqP0F5oY6oSvqZac334JIbLv_Yyohw_Pm0PKYu3bcJAld_z7fRTq2TuFPWr5cl4SNn37HI-88GuxqPqc1q4_rRN_Dw="
SESSION_2 = ""
BOT_TOKEN = ""
MGTUTU_TOKEN = "8592766018:AAFvOc9r8nm38Y32xV7eFkdHkx0nUn05Odc"

MAIN_TARGET = 0
EXTRA_TARGET_SOURCES = []

SPECIAL_ROUTES = {
    -1003503568538: (-1003931644024, MGTUTU_TOKEN, "👍"),
}

CF, MF, DF, CNT_F = "cfg.json", "map.json", "done.json", "cnt.json"
MM_TZ = timezone(timedelta(hours=6, minutes=30))

class KeepAlive(BaseHTTPRequestHandler):
    def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
    def do_HEAD(self): self.send_response(200); self.end_headers()

def lj(p, d):
    if not os.path.exists(p): sj(p, d); return d
    with open(p, "r") as f: return json.load(f)

def sj(p, d):
    with open(p, "w") as f: json.dump(d, f)

def get_routes():
    extra = lj(CF, EXTRA_TARGET_SOURCES)
    r = {gid: (MAIN_TARGET, BOT_TOKEN, "👍") for gid in extra}
    r.update(SPECIAL_ROUTES)
    return r

def bcall(tok, m, p):
    if not tok or "ထည့်ပါ" in tok: return None
    req = urllib.request.Request("https://api." + f"telegram.org/bot{tok}/{m}", data=json.dumps(p).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read().decode())
    except Exception as e: print(f"API Err ({tok[:6]}): {e}", flush=True); return None

async def rbot(tok, cid, mid, em): await asyncio.to_thread(bcall, tok, "setMessageReaction", {"chat_id": cid, "message_id": mid, "reaction": [{"type": "emoji", "emoji": em}]})
async def sbot(tok, cid, txt, rep=None):
    res = await asyncio.to_thread(bcall, tok, "sendMessage", {"chat_id": cid, "text": txt, **({"reply_to_message_id": rep} if rep else {})})
    return res["result"]["message_id"] if (res and res.get("ok")) else None

async def proc(cid, msg):
    route = get_routes().get(cid)
    done = lj(DF, [])
    if not route or not msg or f"{cid}_{msg.id}" in done: return
    tgt, tok, react = route
    done.append(f"{cid}_{msg.id}"); sj(DF, done[-1000:])
    if any([msg.photo, msg.video, msg.sticker, msg.gif, msg.document, msg.voice, msg.audio]): return
    txt = (msg.raw_text or msg.text or "").strip()
    if any(k in txt for k in ("⛔CLOSE⛔", "မဂ်လာနံနက်ခင်းပါခင်ဗျာ", "မဂ်လာညချမ်းပါခင်ဗျာ", "မရတော့ပါ")): return
    if not txt or txt.startswith("/"): return

    if re.search(r'\bcc\b', txt, re.I):
        await rbot(tok, cid, msg.id, "👎"); mm, tmid = lj(MF, {}), None
        if msg.is_reply:
            orig = msg.reply_to_msg_id; await rbot(tok, cid, orig, "👎"); tmid = mm.get(f"{cid}_{orig}")
        else:
            if last := mm.get(f"last_src_{cid}"): await rbot(tok, cid, last, "👎")
            tmid = mm.get(f"last_target_{cid}")
        if tmid:
            await rbot(tok, tgt, tmid, "👎")
            cnts = lj(CNT_F, {})
            if cnts.get(str(cid), 0) > 0: cnts[str(cid)] -= 1; sj(CNT_F, cnts)
        await sbot(tok, tgt, txt, rep=tmid); return

    if re.search(r'(\d{1,2}:\d{2}\s*(am|pm)|T\.\s*[\d,]*\s*/\s*P\.|All\s*[TP]|ဒိုင်ရ|ဒိုင်ပေး|%=)', txt, re.I): return
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    if any(re.search(r'^["\'\s]*[TP][\.\s:=-]*[\d,]+', l, re.I) for l in lines) or not any(re.search(r'\d', l) for l in lines): return

    mt = msg.date.astimezone(MM_TZ) if msg.date else datetime.now(MM_TZ)
    if mt.hour in (9, 11, 13, 15, 17, 19) and ((mt.minute == 25 and mt.second >= 50) or (26 <= mt.minute <= 29)):
        await sbot(tok, cid, "မရတော့ပါ", rep=msg.id); return

    await rbot(tok, cid, msg.id, react)
    if sid := await sbot(tok, tgt, txt):
        mm = lj(MF, {}); mm[f"{cid}_{msg.id}"] = sid; mm[f"last_src_{cid}"] = msg.id; mm[f"last_target_{cid}"] = sid
        sj(MF, {k: mm[k] for k in list(mm.keys())[-500:]})
        cnts = lj(CNT_F, {}); cnts[str(cid)] = cnts.get(str(cid), 0) + 1; sj(CNT_F, cnts)

def bind(c):
    @c.on(events.NewMessage(pattern=r'^/id$'))
    async def cid(e): await e.reply(f"🆔 `{e.chat_id}`")
    @c.on(events.NewMessage(pattern=r'^/add'))
    async def cadd(e):
        ids = [int(x) for x in re.findall(r'-\d+', e.raw_text)] or [e.chat_id]
        cur = lj(CF, EXTRA_TARGET_SOURCES); sj(CF, list(set(cur + ids))); await e.reply(f"✅ ထပ်တိုးပြီး: `{ids}`")
    @c.on(events.NewMessage(pattern=r'^/remove'))
    async def crem(e):
        ids = [int(x) for x in re.findall(r'-\d+', e.raw_text)] or [e.chat_id]
        cur = lj(CF, EXTRA_TARGET_SOURCES); sj(CF, [x for x in cur if x not in ids]); await e.reply(f"🗑️ ဖယ်ရှားပြီး: `{ids}`")
    @c.on(events.NewMessage(pattern=r'^/list$'))
    async def clst(e): await e.reply("📋 **Routes:**\n" + "\n".join([f"`{k}` ➡️ `{v[0]}` ({v[2]})" for k, v in get_routes().items()]))
    @c.on(events.NewMessage(pattern=r'^/resetcnt$'))
    async def crst(e):
        cnts = lj(CNT_F, {}); cnts[str(e.chat_id)] = 0; sj(CNT_F, cnts); await e.reply("🔄 အရေအတွက် 0 သို့ ပြန်သတ်မှတ်ပြီးပါပြီ")
    @c.on(events.NewMessage)
    async def onm(e):
        if e.chat_id in get_routes(): await proc(e.chat_id, e.message)

async def loop(cs):
    for c in cs:
        for gid in get_routes():
            try:
                async for m in c.iter_messages(gid, limit=5): done = lj(DF, []); done.append(f"{gid}_{m.id}"); sj(DF, done[-1000:])
            except Exception: pass
    while True:
        for c in cs:
            for gid in get_routes():
                try:
                    async for m in c.iter_messages(gid, limit=5): await proc(gid, m)
                except Exception: pass
        await asyncio.sleep(1.0)

async def main():
    cs = []
    for i, s in enumerate([SESSION_1, SESSION_2], 1):
        if s and "ထည့်ပါ" not in s:
            c = TelegramClient(StringSession(s), API_ID, API_HASH); bind(c); await c.start()
            try: await c.get_dialogs()
            except Exception: pass
            cs.append(c); print(f"Acc {i} OK", flush=True)
    async def cl():
        ls = lm = ln = ""
        while True:
            n = datetime.now(MM_TZ); k = f"{n.date()}_{n.hour}"
            if n.hour in (9, 11, 13, 15, 17, 19) and n.minute == 25 and n.second >= 50 and ls != k:
                ls = k; cnts = lj(CNT_F, {})
                for g, (t, tk, _) in get_routes().items():
                    await sbot(tk, g, f"⛔CLOSE⛔\n{cnts.get(str(g), 0)}k"); cnts[str(g)] = 0
                sj(CNT_F, cnts)
            if n.hour == 6 and n.minute == 30 and lm != str(n.date()):
                lm = str(n.date()); sc = set()
                for g, (t, tk, _) in get_routes().items():
                    for c in (g, t):
                        if c and (tk, c) not in sc: sc.add((tk, c)); await sbot(tk, c, "🙏မဂ်လာနံနက်ခင်းပါခင်ဗျာ🙏\n၇-ရက်သားသ္မီးများအားလုံး ကိုယ်စိတ်နှစ်ဖြာ ကျမ္မာ ချမ်းသာကြပါစေ စီးပွားလာဘ်လာဘများ တိုးပွားကြပါစေဗျာ🙏🙏🙏")
            if n.hour == 23 and n.minute == 0 and ln != str(n.date()):
                ln = str(n.date()); sc = set()
                for g, (t, tk, _) in get_routes().items():
                    for c in (g, t):
                        if c and (tk, c) not in sc: sc.add((tk, c)); await sbot(tk, c, "မဂ်လာညချမ်းပါခင်ဗျာ အလုပ်အကိုင်တွေ ပိုအဆင်ပြေပါစေလို့ Tu² မှ ဆုမွန်ကောင်းတောင်းအပ်ပါတယ်ဗျာ")
            await asyncio.sleep(0.5)
    asyncio.create_task(loop(cs)); asyncio.create_task(cl()); await asyncio.gather(*(c.run_until_disconnected() for c in cs))

if __name__ == "__main__":
    threading.Thread(target=lambda: HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), KeepAlive).serve_forever(), daemon=True).start(); asyncio.run(main())
