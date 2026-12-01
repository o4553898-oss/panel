import os, json, uuid, smtplib, subprocess
from email.mime.text import MIMEText
from flask import Flask, request, session, redirect, render_template_string, send_from_directory
from datetime import datetime

app = Flask(__name__)
app.secret_key = "ptero_2026_final"
os.makedirs("containers", exist_ok=True)
DB_FILE = "db.json"

def load_db():
    if os.path.exists(DB_FILE):
        try:
            d = json.load(open(DB_FILE))
            return d.get("users", {"ratedyt67@gmail.com": {"pwd": "2026888", "dev": True}}), d.get("srvs", [])
        except: pass
    return {"ratedyt67@gmail.com": {"pwd": "2026888", "dev": True}}, []

def save_db():
    json.dump({"users": USERS, "srvs": SRVS}, open(DB_FILE, "w"), ensure_ascii=False, indent=2)

USERS, SRVS = load_db()
INVITES, PROCS = {}, {}

UI = """<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box;font-family:sans-serif}body{background:#0f172a;color:#f1f5f9;margin:0;font-size:14px}
.top{background:#1e293b;border-bottom:1px solid #334155;padding:0 16px;height:54px;display:flex;justify-content:space-between;align-items:center}
.logo{display:flex;align-items:center;gap:10px;font-weight:700;font-size:16px;color:#fff;text-decoration:none}
.sub{background:#1e293b;border-bottom:1px solid #334155;padding:0 16px;display:flex;overflow-x:auto;gap:22px}
.sub a{color:#94a3b8;text-decoration:none;padding:13px 2px;font-size:13px;font-weight:500;white-space:nowrap;border-bottom:2px solid transparent}
.sub a.act{color:#38bdf8;border-bottom-color:#38bdf8;font-weight:600}
.wrap{max-width:1200px;margin:20px auto;padding:0 16px}
.grid{display:grid;grid-template-columns:1fr;gap:16px}@media(min-width:820px){.grid{grid-template-columns:2.4fr 1fr}}
.card{background:#1e293b;border:1px solid #334155;border-radius:8px;padding:18px;margin-bottom:14px}
.stat{background:#1e293b;border:1px solid #334155;border-radius:8px;padding:12px 16px;margin-bottom:10px}
.stat-hd{display:flex;justify-content:space-between;color:#94a3b8;font-size:11px;font-weight:700;text-transform:uppercase;margin-bottom:6px}
.stat b{font-size:14px;color:#f8fafc;font-family:monospace}
.bar{background:#0f172a;height:6px;border-radius:99px;overflow:hidden;margin-top:8px}
.bar i{display:block;height:100%;background:#38bdf8;border-radius:99px}
.term-box{border:1px solid #334155;border-radius:8px;overflow:hidden}
.term-top{background:#0f172a;padding:8px 12px;border-bottom:1px solid #1e293b;display:flex;gap:6px;align-items:center}
.dot{width:10px;height:10px;border-radius:50%;display:inline-block}
.term{background:#090d16;color:#cbd5e1;font-family:monospace;font-size:12px;padding:14px;height:300px;overflow-y:auto;line-height:1.6;white-space:pre-wrap}
.cmd{display:flex;background:#0f172a;border-top:1px solid #1e293b;align-items:center;padding-left:12px}
.cmd input{flex:1;background:transparent;border:none;color:#fff;padding:11px 8px;font-family:monospace;outline:none;font-size:13px}
.btn{border:none;padding:8px 14px;border-radius:6px;color:#fff;font-size:12px;font-weight:600;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:6px}
.b-blue{background:#0284c7}.b-green{background:#10b981}.b-yel{background:#f59e0b;color:#0f172a}.b-red{background:#ef4444}.b-gray{background:#475569}
.inp{width:100%;padding:10px 12px;margin:4px 0 12px;background:#0f172a;border:1px solid #334155;color:#fff;border-radius:6px;outline:none}
.frow{padding:11px 12px;border-bottom:1px solid #334155;display:flex;justify-content:space-between;align-items:center}
</style></head><body>
<div class="top"><a href="/dash" class="logo"><svg width="24" height="24" viewBox="0 0 24 24" fill="#38bdf8"><path d="M12 2L2 7l10 5 10-5-10-5zm0 7.5L4.5 6 12 2.5 19.5 6 12 9.5zm0 3.5l-10-5v4l10 5 10-5v-4l-10 5zm0 5l-10-5v4l10 5 10-5v-4l-10 5z"/></svg><span>Pterodactyl</span></a>
<div style="display:flex;align-items:center;gap:14px">{% if session.get('dev') %}<a href="/admin" style="color:#38bdf8;font-size:13px;font-weight:600;text-decoration:none">⚙️ 管理員後台</a>{% endif %}
{% if session.get('email') %}<a href="/out" style="color:#94a3b8;font-size:13px;text-decoration:none">登出</a>{% endif %}</div></div>
{{ body|safe }}</body></html>"""

@app.route("/", methods=["GET", "POST"])
def idx():
    if session.get("email"): return redirect("/dash")
    err = ""
    if request.method == "POST":
        em, pw = request.form.get("email","").strip().lower(), request.form.get("pwd","").strip()
        if em in USERS and USERS[em]["pwd"] == pw:
            session["email"], session["dev"] = em, USERS[em]["dev"]
            return redirect("/dash")
        err = "電子郵件或密碼錯誤"
    return render_template_string(UI, body=f'<div class="wrap" style="max-width:380px;margin-top:50px"><div class="card"><h3 style="margin-top:0">Login to Continue</h3><p style="color:#ef4444;font-size:12px">{err}</p><form method="POST"><input class="inp" type="email" name="email" placeholder="Email Address" required><input class="inp" type="password" name="pwd" placeholder="Password" required><button class="btn b-blue" style="width:100%">LOGIN</button></form></div></div>')

@app.route("/setup/<tk>", methods=["GET", "POST"])
def setup(tk):
    inv = INVITES.get(tk)
    if not inv: return render_template_string(UI, body='<div class="wrap"><div class="card" style="color:#ef4444">❌ 邀請連結無效或已過期</div></div>')
    if request.method == "POST":
        USERS[inv["email"]] = {"pwd": request.form["pwd"].strip(), "dev": inv["dev"]}
        del INVITES[tk]; save_db()
        session["email"], session["dev"] = inv["email"], inv["dev"]
        return redirect("/dash")
    return render_template_string(UI, body=f'<div class="wrap" style="max-width:400px;margin-top:40px"><div class="card"><h3>✉️ 設定您的登入密碼</h3><p style="font-size:13px;color:#94a3b8">受邀信箱：<b>{inv["email"]}</b></p><form method="POST"><input class="inp" type="password" name="pwd" placeholder="請輸入新密碼" required><button class="btn b-green" style="width:100%">確認啟用並登入</button></form></div></div>')
@app.route("/dash")
def dash():
    if not session.get("email"): return redirect("/")
    is_dev = session.get("dev")
    lst = SRVS if is_dev else [s for s in SRVS if s["owner"] == session["email"]]
    rows = ""
    for s in lst:
        run = s["id"] in PROCS and PROCS[s["id"]].poll() is None
        if s.get("ban"):
            ctrl = f'<a href="/unban/{s["id"]}" class="btn b-green">✔ 解除停權</a> <a href="/del_srv/{s["id"]}" class="btn b-red">刪除</a>' if is_dev else '<span style="font-size:12px;color:#ef4444;font-weight:bold">🚫 專案已停權</span>'
            rows += f'<div class="card" style="display:flex;justify-content:space-between;align-items:center;border-left:4px solid #ef4444;background:#271519"><div><b>{s["name"]}</b> <small style="color:#fca5a5">(停權原因：{s["ban"]})</small><br><small style="color:#94a3b8">{s["owner"]} • CPU {s["cpu"]}% • RAM {s["ram"]}M</small></div><div style="display:flex;gap:6px">{ctrl}</div></div>'
        elif not s.get("ok"):
            ctrl = f'<a href="/approve/{s["id"]}" class="btn b-green">✔ 允許建立</a> <a href="/del_srv/{s["id"]}" class="btn b-red">刪除</a>' if is_dev else '<span style="font-size:12px;color:#fbbf24;font-weight:600">🟡 正在建立 (待開發者允許)</span>'
            rows += f'<div class="card" style="display:flex;justify-content:space-between;align-items:center;border-left:4px solid #f59e0b"><div><b>{s["name"]}</b><br><small style="color:#94a3b8">{s["owner"]} • CPU {s["cpu"]}% • RAM {s["ram"]}M</small></div><div style="display:flex;gap:6px">{ctrl}</div></div>'
        else:
            dev_acts = f'<a href="/ban/{s["id"]}" class="btn b-yel" style="padding:4px 8px">停權</a> <a href="/del_srv/{s["id"]}" class="btn b-red" style="padding:4px 8px">刪除</a>' if is_dev else ""
            rows += f'<div class="card" style="display:flex;justify-content:space-between;align-items:center;border-left:4px solid {"#10b981" if run else "#3b82f6"}"><a href="/srv/{s["id"]}/console" style="text-decoration:none;color:inherit;flex:1"><b>{s["name"]}</b><br><small style="color:#94a3b8">{s["owner"]} • CPU {s["cpu"]}% • RAM {s["ram"]}M • Disk {s["disk"]}M</small></a><div style="display:flex;gap:6px;align-items:center"><span style="font-size:11px;padding:4px 8px;border-radius:12px;background:{"#064e3b" if run else "#1e293b"}">{"Online" if run else "Offline"}</span>{dev_acts}</div></div>'
    can_req = is_dev or len(lst) < 1
    req_btn = '<a href="/req_srv" class="btn b-blue">+ 申請建立專案</a>' if can_req else '<span style="font-size:12px;color:#94a3b8">已達上限 (每人限 1 個專案)</span>'
    return render_template_string(UI, body=f'<div class="wrap"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px"><h3 style="margin:0">{"所有伺服器專案 (開發者全域)" if is_dev else "我的伺服器"}</h3>{req_btn}</div>{rows or "<div class=card style=color:#94a3b8;text-align:center>尚無專案</div>"}</div>')
@app.route("/approve/<sid>")
def approve(sid):
    if session.get("dev"):
        s = next((x for x in SRVS if x["id"] == sid), None)
        if s: s["ok"] = True; save_db()
    return redirect("/dash")

@app.route("/ban/<sid>", methods=["GET", "POST"])
def ban_srv(sid):
    if not session.get("dev"): return redirect("/dash")
    s = next((x for x in SRVS if x["id"] == sid), None)
    if not s: return redirect("/dash")
    if request.method == "POST":
        rsn = request.form.get("reason", "").strip()
        if rsn:
            if sid in PROCS and PROCS[sid].poll() is None: PROCS[sid].terminate()
            s["ban"] = rsn; save_db()
            return redirect("/dash")
    return render_template_string(UI, body=f'<div class="wrap" style="max-width:440px"><div class="card"><h3 style="margin-top:0;color:#ef4444">🚫 停權專案：{s["name"]}</h3><form method="POST"><label style="font-size:12px;color:#94a3b8">停權原因 (必填)</label><input class="inp" name="reason" placeholder="請輸入違規或停權原因..." required><button class="btn b-red">確認停權並強制停止</button> <a href="/dash" class="btn b-gray">取消</a></form></div></div>')
@app.route("/unban/<sid>")
def unban_srv(sid):
    if session.get("dev"):
        s = next((x for x in SRVS if x["id"] == sid), None)
        if s: s.pop("ban", None); save_db()
    return redirect("/dash")

@app.route("/del_srv/<sid>")
def del_srv(sid):
    if session.get("dev"):
        if sid in PROCS and PROCS[sid].poll() is None: PROCS[sid].terminate()
        SRVS[:] = [x for x in SRVS if x["id"] != sid]; save_db()
    return redirect("/dash")

@app.route("/del_user/<em_target>")
def del_user(em_target):
    if session.get("dev") and em_target != session.get("email") and em_target in USERS:
        del USERS[em_target]
        for s in [x for x in SRVS if x["owner"] == em_target]:
            if s["id"] in PROCS and PROCS[s["id"]].poll() is None: PROCS[s["id"]].terminate()
        SRVS[:] = [x for x in SRVS if x["owner"] != em_target]; save_db()
    return redirect("/admin")
@app.route("/req_srv", methods=["GET", "POST"])
def req_srv():
    if not session.get("email"): return redirect("/")
    if not session.get("dev") and len([s for s in SRVS if s["owner"] == session["email"]]) >= 1:
        return redirect("/dash")
    if request.method == "POST":
        sid = str(int(datetime.now().timestamp()))
        p = f"containers/srv_{sid}"
        os.makedirs(p, exist_ok=True)
        with open(f"{p}/app.py", "w") as f: f.write('print("Bot server started!")\n')
        SRVS.append({"id": sid, "owner": session["email"], "name": request.form.get("n") or f"Server #{len(SRVS)+1}", "cpu": request.form["cpu"], "ram": request.form["ram"], "disk": request.form["disk"], "port": str(25565+len(SRVS)+1), "startup": "python -u app.py", "ok": bool(session.get("dev")), "logs": "[Daemon]: Provisioning container...\n"})
        save_db()
        return redirect("/dash")
    return render_template_string(UI, body='<div class="wrap" style="max-width:460px"><div class="card"><h3 style="margin-top:0">➕ 申請建立新專案 (每人限 1 個)</h3><form method="POST"><input class="inp" name="n" placeholder="專案名稱 (留空自動編號)"><input class="inp" type="number" name="cpu" value="100" placeholder="CPU (%)" required><input class="inp" type="number" name="ram" value="512" placeholder="記憶體 (MiB)" required><input class="inp" type="number" name="disk" value="2048" placeholder="硬碟 (MiB)" required><button class="btn b-green">送出申請</button> <a href="/dash" class="btn b-gray">取消</a></form></div></div>')
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("dev"): return redirect("/dash")
    msg = ""
    if request.method == "POST":
        if request.form.get("act") == "inv":
            em = request.form["em"].strip().lower()
            tk = uuid.uuid4().hex[:8]
            INVITES[tk] = {"email": em, "dev": bool(request.form.get("is_dev"))}
            link = f"{request.host_url.rstrip('/')}/setup/{tk}"
            gm, gp = os.environ.get("MY_GMAIL", ""), os.environ.get("MY_GMAIL_PASS", "")
            try:
                m = MIMEText(f"您好，開發者已邀請您加入託管面板，請點擊下方網址設定您的登入密碼：\n{link}", "plain", "utf-8")
                m["Subject"], m["From"], m["To"] = "Pterodactyl 帳號啟用邀請", gm, em
                with smtplib.SMTP("smtp." + "gmail.com", 587, timeout=15) as s:
                    s.starttls(); s.login(gm, gp); s.send_message(m)
                msg = f"✅ 邀請信已成功寄出至 {em}！"
            except Exception as e:
                msg = f"❌ 寄信錯誤：{e}（備用連結：{link}）"
        elif request.form.get("act") == "srv":
            sid = str(int(datetime.now().timestamp()))
            p = f"containers/srv_{sid}"
            os.makedirs(p, exist_ok=True)
            with open(f"{p}/app.py", "w") as f: f.write('print("Bot server started!")\n')
            SRVS.append({"id": sid, "owner": request.form["owner"].strip().lower(), "name": request.form.get("n") or f"Server #{len(SRVS)+1}", "cpu": request.form["cpu"], "ram": request.form["ram"], "disk": request.form["disk"], "port": str(25565+len(SRVS)+1), "startup": "python -u app.py", "ok": True, "logs": "[Daemon]: Ready.\n"})
            save_db()
            return redirect("/dash")
    ulist = "".join([f"<div style='padding:8px 0;border-bottom:1px solid #334155;display:flex;justify-content:space-between;align-items:center'><span>{k} ({'開發者' if v['dev'] else '一般用戶'})</span>{f'<a href=/del_user/{k} class=\"btn b-red\" style=\"padding:3px 8px\">刪除帳號</a>' if k!=session['email'] else '<small style=color:#38bdf8>目前登入</small>'}</div>" for k, v in USERS.items()])
    return render_template_string(UI, body=f'<div class="wrap"><p style="color:#10b981">{msg}</p><div class="grid"><div class="card"><h3 style="margin-top:0">➕ 建立伺服器</h3><form method="POST"><input type="hidden" name="act" value="srv"><input class="inp" name="n" placeholder="名稱(留空自動編號)"><input class="inp" type="email" name="owner" value="{session["email"]}" required><input class="inp" type="number" name="cpu" value="100" required><input class="inp" type="number" name="ram" value="512" required><input class="inp" type="number" name="disk" value="2048" required><button class="btn b-green">建立</button></form></div><div class="card"><h3 style="margin-top:0">✉️ 寄送 Email 邀請</h3><form method="POST"><input type="hidden" name="act" value="inv"><input class="inp" type="email" name="em" placeholder="對方電子郵件" required><label><input type="checkbox" name="is_dev"> 開發者權限</label><br><br><button class="btn b-blue">發送真實信件</button></form><hr style="border-color:#334155;margin:16px 0"><b>👥 已註冊帳號管理</b>{ulist}</div></div></div>')
@app.route("/dl/<sid>/<fn>")
def dl(sid, fn):
    if not session.get("email"): return redirect("/")
    return send_from_directory(f"containers/srv_{sid}", fn, as_attachment=True)

@app.route("/del/<sid>/<fn>")
def delf(sid, fn):
    if not session.get("email"): return redirect("/")
    fp = f"containers/srv_{sid}/{fn}"
    if os.path.exists(fp): os.remove(fp)
    return redirect(f"/srv/{sid}/files")

@app.route("/srv/<sid>/<tab>", methods=["GET", "POST"])
def srv(sid, tab):
    s = next((x for x in SRVS if x["id"] == sid), None)
    if not s or not s.get("ok") or s.get("ban"): return redirect("/dash")
    p = f"containers/srv_{sid}"
    run = sid in PROCS and PROCS[sid].poll() is None
    if tab == "console" and request.method == "POST" and request.form.get("cmd"):
        c = request.form["cmd"]
        s["logs"] += f"container@pterodactyl~ {c}\n[Daemon]: Executed '{c}'\n"
        return redirect(f"/srv/{sid}/console")
    if tab == "files" and request.method == "POST":
        if "upfile" in request.files and request.files["upfile"].filename:
            f = request.files["upfile"]; f.save(f"{p}/{f.filename}")
        elif request.form.get("newfile"):
            open(f"{p}/{request.form['newfile'].strip()}", "w").close()
        elif request.form.get("fname"):
            with open(f"{p}/{request.form['fname']}", "w") as f: f.write(request.form.get("fcode",""))
        return redirect(f"/srv/{sid}/files")
    if tab == "startup" and request.method == "POST":
        s["startup"] = request.form.get("startup", "python -u app.py"); save_db()
    nav = "".join([f'<a href="/srv/{sid}/{k}" class="{"act" if tab==k else ""}">{v}</a>' for k,v in [("console","Console"),("files","Files"),("net","Network"),("startup","Startup")]])
    if tab == "console":
        rlog = open(f"{p}/console.log").read() if os.path.exists(f"{p}/console.log") else ""
        main = f'''<div class="grid"><div><div style="margin-bottom:10px;display:flex;gap:8px"><a href="/act/{sid}/start" class="btn b-green">▶ Start</a><a href="/act/{sid}/restart" class="btn b-yel">↻ Restart</a><a href="/act/{sid}/stop" class="btn b-red">⏹ Stop</a></div>
        <div class="term-box"><div class="term-top"><span class="dot" style="background:#ef4444"></span><span class="dot" style="background:#f59e0b"></span><span class="dot" style="background:#10b981"></span><small style="color:#64748b;margin-left:6px;font-family:monospace">container@pterodactyl~</small></div>
        <div class="term">{s["logs"]}{rlog}</div><form method="POST" class="cmd"><span style="color:#38bdf8;font-family:monospace">$</span><input name="cmd" placeholder="Type a command..."><button class="btn b-blue" style="border-radius:0">Send</button></form></div></div><div>
        <div class="stat"><div class="stat-hd"><span>Address</span></div><b>://serveousercontent.com</b></div>
        <div class="stat"><div class="stat-hd"><span>Status</span></div><b>{"🟢 Online" if run else "🔴 Offline"}</b></div>
        <div class="stat"><div class="stat-hd"><span>CPU Load</span><span>{"3.2%" if run else "0%"} / {s["cpu"]}%</span></div><div class="bar"><i style="width:{"15%" if run else "0%"}"></i></div></div>
        <div class="stat"><div class="stat-hd"><span>Memory</span><span>{"68M" if run else "0M"} / {s["ram"]}M</span></div><div class="bar"><i style="width:{"25%" if run else "0%"}"></i></div></div>
        <div class="stat"><div class="stat-hd"><span>Disk Space</span><span>14M / {s["disk"]}M</span></div><div class="bar"><i style="width:8%"></i></div></div></div></div>'''
    elif tab == "files":
        ef = request.args.get("edit")
        if ef and os.path.exists(f"{p}/{ef}"):
            main = f'<div class="card"><b>Editing: {ef}</b><form method="POST"><input type="hidden" name="fname" value="{ef}"><textarea class="inp" style="height:240px;font-family:monospace" name="fcode">{open(f"{p}/{ef}").read()}</textarea><button class="btn b-green">Save File</button> <a href="/srv/{sid}/files" class="btn b-gray">Back</a></form></div>'
        else:
            fl = "".join([f'<div class="frow"><div style="display:flex;align-items:center;gap:10px"><input type="checkbox"><a href="/srv/{sid}/files?edit={f}" style="color:#38bdf8;text-decoration:none;font-weight:500">📄 {f}</a></div><div style="display:flex;gap:8px;align-items:center"><small style="color:#64748b">{os.path.getsize(p+"/"+f)} B</small><a href="/dl/{sid}/{f}" class="btn b-gray" style="padding:4px 8px">下載</a><a href="/del/{sid}/{f}" class="btn b-red" style="padding:4px 8px">刪除</a></div></div>' for f in os.listdir(p) if f!="console.log"])
            main = f'<div class="card"><div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;justify-content:space-between"><form method="POST" style="display:flex;gap:6px"><input class="inp" style="margin:0;width:160px" name="newfile" placeholder="New file (bot.py)" required><button class="btn b-green">+ Create</button></form><form method="POST" enctype="multipart/form-data" style="display:flex;gap:6px"><input type="file" name="upfile" style="font-size:12px;color:#94a3b8;width:160px"><button class="btn b-blue">Upload</button></form></div><div style="border:1px solid #334155;border-radius:6px">{fl}</div></div>'
    elif tab == "net":
        main = f'<div class="card"><small style="color:#94a3b8">PRIMARY ALLOCATION</small><h4>://serveousercontent.com (Port {s["port"]})</h4></div>'
    else:
        main = f'<div class="card"><form method="POST"><label style="color:#94a3b8;font-size:12px">STARTUP COMMAND</label><input class="inp" name="startup" value="{s["startup"]}"><button class="btn b-blue">Save Startup</button></form></div>'
    return render_template_string(UI, body=f'<div class="sub"><a href="/dash">← Servers</a>{nav}</div><div class="wrap"><h3 style="margin:0 0 14px">{s["name"]}</h3>{main}</div>')
@app.route("/act/<sid>/<c>")
def act(sid, c):
    s = next((x for x in SRVS if x["id"] == sid), None)
    if s and s.get("ok") and not s.get("ban"):
        p = f"containers/srv_{sid}"
        if sid in PROCS and PROCS[sid].poll() is None: PROCS[sid].terminate()
        if c in ["start","restart"]:
            PROCS[sid] = subprocess.Popen(s["startup"].split(), cwd=p, stdout=open(f"{p}/console.log","w"), stderr=subprocess.STDOUT)
            s["logs"] += f"[{datetime.now().strftime('%H:%M:%S')}] [Pterodactyl Daemon]: Server marked as running...\n"
        else: s["logs"] += f"[{datetime.now().strftime('%H:%M:%S')}] [Pterodactyl Daemon]: Server marked as offline...\n"
    return redirect(f"/srv/{sid}/console")

@app.route("/out")
def out():
    session.clear()
    return redirect("/")

app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
UI = """"""


@app.route("/", methods=["GET", "POST"])
def idx():
    if session.get("email"): return redirect("/dash")
    err = ""
    if request.method == "POST":
        em, pw = request.form.get("email","").strip().lower(), request.form.get("pwd","").strip()
        if em in USERS and USERS[em]["pwd"] == pw:
            session["email"], session["dev"] = em, USERS[em]["dev"]
            return redirect("/dash")
        err = "電子郵件或密碼錯誤"
    return render_template_string(UI, body=f'<div class="wrap" style="max-width:380px;margin-top:50px"><div class="card"><h3 style="margin-top:0">Login to Continue</h3><p style="color:#ef4444;font-size:12px">{err}</p><form method="POST"><input class="inp" type="email" name="email" placeholder="Email Address" required><input class="inp" type="password" name="pwd" placeholder="Password" required><button class="btn b-blue" style="width:100%">LOGIN</button></form></div></div>')

@app.route("/setup/<tk>", methods=["GET", "POST"])
def setup(tk):
    inv = INVITES.get(tk)
    if not inv: return render_template_string(UI, body='<div class="wrap"><div class="card" style="color:#ef4444">❌ 邀請連結無效或已過期</div></div>')
    if request.method == "POST":
        USERS[inv["email"]] = {"pwd": request.form["pwd"].strip(), "dev": inv["dev"]}
        del INVITES[tk]; save_db()
        session["email"], session["dev"] = inv["email"], inv["dev"]
        return redirect("/dash")
    return render_template_string(UI, body=f'<div class="wrap" style="max-width:400px;margin-top:40px"><div class="card"><h3>✉️ 設定您的登入密碼</h3><p style="font-size:13px;color:#94a3b8">受邀信箱：<b>{inv["email"]}</b></p><form method="POST"><input class="inp" type="password" name="pwd" placeholder="請輸入新密碼" required><button class="btn b-green" style="width:100%">確認啟用並登入</button></form></div></div>')

@app.route("/dash")
def dash():
    if not session.get("email"): return redirect("/")
    is_dev = session.get("dev")
    lst = SRVS if is_dev else [s for s in SRVS if s["owner"] == session["email"]]
    rows = ""
    for s in lst:
        run = s["id"] in PROCS and PROCS[s["id"]].poll() is None
        if s.get("ban"):
            ctrl = f'<a href="/unban/{s["id"]}" class="btn b-green">✔ 解除停權</a> <a href="/del_srv/{s["id"]}" class="btn b-red">刪除</a>' if is_dev else '<span style="font-size:12px;color:#ef4444;font-weight:bold">🚫 專案已停權</span>'
            rows += f'<div class="card" style="display:flex;justify-content:space-between;align-items:center;border-left:4px solid #ef4444;background:#271519"><div><b>{s["name"]}</b> <small style="color:#fca5a5">(停權原因：{s["ban"]})</small><br><small style="color:#94a3b8">{s["owner"]} • CPU {s["cpu"]}% • RAM {s["ram"]}M</small></div><div style="display:flex;gap:6px">{ctrl}</div></div>'
        elif not s.get("ok"):
            ctrl = f'<a href="/approve/{s["id"]}" class="btn b-green">✔ 允許建立</a> <a href="/del_srv/{s["id"]}" class="btn b-red">刪除</a>' if is_dev else '<span style="font-size:12px;color:#fbbf24;font-weight:600">🟡 正在建立 (待開發者允許)</span>'
            rows += f'<div class="card" style="display:flex;justify-content:space-between;align-items:center;border-left:4px solid #f59e0b"><div><b>{s["name"]}</b><br><small style="color:#94a3b8">{s["owner"]} • CPU {s["cpu"]}% • RAM {s["ram"]}M</small></div><div style="display:flex;gap:6px">{ctrl}</div></div>'
        else:
            dev_acts = f'<a href="/ban/{s["id"]}" class="btn b-yel" style="padding:4px 8px">停權</a> <a href="/del_srv/{s["id"]}" class="btn b-red" style="padding:4px 8px">刪除</a>' if is_dev else ""
            rows += f'<div class="card" style="display:flex;justify-content:space-between;align-items:center;border-left:4px solid {"#10b981" if run else "#3b82f6"}"><a href="/srv/{s["id"]}/console" style="text-decoration:none;color:inherit;flex:1"><b>{s["name"]}</b><br><small style="color:#94a3b8">{s["owner"]} • CPU {s["cpu"]}% • RAM {s["ram"]}M • Disk {s["disk"]}M</small></a><div style="display:flex;gap:6px;align-items:center"><span style="font-size:11px;padding:4px 8px;border-radius:12px;background:{"#064e3b" if run else "#1e293b"}">{"Online" if run else "Offline"}</span>{dev_acts}</div></div>'
    can_req = is_dev or len(lst) < 1
    req_btn = '<a href="/req_srv" class="btn b-blue">+ 申請建立專案</a>' if can_req else '<span style="font-size:12px;color:#94a3b8">已達上限 (每人限 1 個專案)</span>'
    return render_template_string(UI, body=f'<div class="wrap"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px"><h3 style="margin:0">{"所有伺服器專案 (開發者全域)" if is_dev else "我的伺服器"}</h3>{req_btn}</div>{rows or "<div class=card style=color:#94a3b8;text-align:center>尚無專案</div>"}</div>')

@app.route("/approve/<sid>")
def approve(sid):
    if session.get("dev"):
        s = next((x for x in SRVS if x["id"] == sid), None)
        if s: s["ok"] = True; save_db()
    return redirect("/dash")

@app.route("/ban/<sid>", methods=["GET", "POST"])
def ban_srv(sid):
    if not session.get("dev"): return redirect("/dash")
    s = next((x for x in SRVS if x["id"] == sid), None)
    if not s: return redirect("/dash")
    if request.method == "POST":
        rsn = request.form.get("reason", "").strip()
        if rsn:
            if sid in PROCS and PROCS[sid].poll() is None: PROCS[sid].terminate()
            s["ban"] = rsn; save_db()
            return redirect("/dash")
    return render_template_string(UI, body=f'<div class="wrap" style="max-width:440px"><div class="card"><h3 style="margin-top:0;color:#ef4444">🚫 停權專案：{s["name"]}</h3><form method="POST"><label style="font-size:12px;color:#94a3b8">停權原因 (必填)</label><input class="inp" name="reason" placeholder="請輸入違規或停權原因..." required><button class="btn b-red">確認停權並強制停止</button> <a href="/dash" class="btn b-gray">取消</a></form></div></div>')

@app.route("/unban/<sid>")
def unban_srv(sid):
    if session.get("dev"):
        s = next((x for x in SRVS if x["id"] == sid), None)
        if s: s.pop("ban", None); save_db()
    return redirect("/dash")

@app.route("/del_srv/<sid>")
def del_srv(sid):
    if session.get("dev"):
        if sid in PROCS and PROCS[sid].poll() is None: PROCS[sid].terminate()
        SRVS[:] = [x for x in SRVS if x["id"] != sid]; save_db()
    return redirect("/dash")

@app.route("/del_user/<em_target>")
def del_user(em_target):
    if session.get("dev") and em_target != session.get("email") and em_target in USERS:
        del USERS[em_target]
        for s in [x for x in SRVS if x["owner"] == em_target]:
            if s["id"] in PROCS and PROCS[s["id"]].poll() is None: PROCS[s["id"]].terminate()
        SRVS[:] = [x for x in SRVS if x["owner"] != em_target]; save_db()
    return redirect("/admin")

@app.route("/req_srv", methods=["GET", "POST"])
def req_srv():
    if not session.get("email"): return redirect("/")
    if not session.get("dev") and len([s for s in SRVS if s["owner"] == session["email"]]) >= 1:
        return redirect("/dash")
    if request.method == "POST":
        sid = str(int(datetime.now().timestamp()))
        p = f"containers/srv_{sid}"
        os.makedirs(p, exist_ok=True)
        with open(f"{p}/app.py", "w") as f: f.write('print("Bot server started!")\n')
        SRVS.append({"id": sid, "owner": session["email"], "name": request.form.get("n") or f"Server #{len(SRVS)+1}", "cpu": request.form["cpu"], "ram": request.form["ram"], "disk": request.form["disk"], "port": str(25565+len(SRVS)+1), "startup": "python -u app.py", "ok": bool(session.get("dev")), "logs": "[Daemon]: Provisioning container...\n"})
        save_db()
        return redirect("/dash")
    return render_template_string(UI, body='<div class="wrap" style="max-width:460px"><div class="card"><h3 style="margin-top:0">➕ 申請建立新專案 (每人限 1 個)</h3><form method="POST"><input class="inp" name="n" placeholder="專案名稱 (留空自動編號)"><input class="inp" type="number" name="cpu" value="100" placeholder="CPU (%)" required><input class="inp" type="number" name="ram" value="512" placeholder="記憶體 (MiB)" required><input class="inp" type="number" name="disk" value="2048" placeholder="硬碟 (MiB)" required><button class="btn b-green">送出申請</button> <a href="/dash" class="btn b-gray">取消</a></form></div></div>')

@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("dev"): return redirect("/dash")
    msg = ""
    if request.method == "POST":
        if request.form.get("act") == "inv":
            em = request.form["em"].strip().lower()
            tk = uuid.uuid4().hex[:8]
            INVITES[tk] = {"email": em, "dev": bool(request.form.get("is_dev"))}
            link = f"{request.host_url.rstrip('/')}/setup/{tk}"
            gm, gp = os.environ.get("MY_GMAIL", ""), os.environ.get("MY_GMAIL_PASS", "")
            try:
                m = MIMEText(f"您好，開發者已邀請您加入託管面板，請點擊下方網址設定您的登入密碼：\n{link}", "plain", "utf-8")
                m["Subject"], m["From"], m["To"] = "Pterodactyl 帳號啟用邀請", gm, em
                with smtplib.SMTP("smtp." + "gmail.com", 587, timeout=15) as s:
                    s.starttls(); s.login(gm, gp); s.send_message(m)
                msg = f"✅ 邀請信已成功寄出至 {em}！"
            except Exception as e:
                msg = f"❌ 寄信錯誤：{e}（備用連結：{link}）"
        elif request.form.get("act") == "srv":
            sid = str(int(datetime.now().timestamp()))
            p = f"containers/srv_{sid}"
            os.makedirs(p, exist_ok=True)
            with open(f"{p}/app.py", "w") as f: f.write('print("Bot server started!")\n')
            SRVS.append({"id": sid, "owner": request.form["owner"].strip().lower(), "name": request.form.get("n") or f"Server #{len(SRVS)+1}", "cpu": request.form["cpu"], "ram": request.form["ram"], "disk": request.form["disk"], "port": str(25565+len(SRVS)+1), "startup": "python -u app.py", "ok": True, "logs": "[Daemon]: Ready.\n"})
            save_db()
            return redirect("/dash")
    ulist = "".join([f"<div style='padding:8px 0;border-bottom:1px solid #334155;display:flex;justify-content:space-between;align-items:center'><span>{k} ({'開發者' if v['dev'] else '一般用戶'})</span>{f'<a href=/del_user/{k} class=\"btn b-red\" style=\"padding:3px 8px\">刪除帳號</a>' if k!=session['email'] else '<small style=color:#38bdf8>目前登入</small>'}</div>" for k, v in USERS.items()])
    return render_template_string(UI, body=f'<div class="wrap"><p style="color:#10b981">{msg}</p><div class="grid"><div class="card"><h3 style="margin-top:0">➕ 建立伺服器</h3><form method="POST"><input type="hidden" name="act" value="srv"><input class="inp" name="n" placeholder="名稱(留空自動編號)"><input class="inp" type="email" name="owner" value="{session["email"]}" required><input class="inp" type="number" name="cpu" value="100" required><input class="inp" type="number" name="ram" value="512" required><input class="inp" type="number" name="disk" value="2048" required><button class="btn b-green">建立</button></form></div><div class="card"><h3 style="margin-top:0">✉️ 寄送 Email 邀請</h3><form method="POST"><input type="hidden" name="act" value="inv"><input class="inp" type="email" name="em" placeholder="對方電子郵件" required><label><input type="checkbox" name="is_dev"> 開發者權限</label><br><br><button class="btn b-blue">發送真實信件</button></form><hr style="border-color:#334155;margin:16px 0"><b>👥 已註冊帳號管理</b>{ulist}</div></div></div>')

@app.route("/dl/<sid>/<fn>")
def dl(sid, fn):
    if not session.get("email"): return redirect("/")
    return send_from_directory(f"containers/srv_{sid}", fn, as_attachment=True)

@app.route("/del/<sid>/<fn>")
def delf(sid, fn):
    if not session.get("email"): return redirect("/")
    fp = f"containers/srv_{sid}/{fn}"
    if os.path.exists(fp): os.remove(fp)
    return redirect(f"/srv/{sid}/files")

@app.route("/srv/<sid>/<tab>", methods=["GET", "POST"])
def srv(sid, tab):
    s = next((x for x in SRVS if x["id"] == sid), None)
    if not s or not s.get("ok") or s.get("ban"): return redirect("/dash")
    p = f"containers/srv_{sid}"
    run = sid in PROCS and PROCS[sid].poll() is None
    if tab == "console" and request.method == "POST" and request.form.get("cmd"):
        c = request.form["cmd"]
        s["logs"] += f"container@pterodactyl~ {c}\n[Daemon]: Executed '{c}'\n"
        return redirect(f"/srv/{sid}/console")
    if tab == "files" and request.method == "POST":
        if "upfile" in request.files and request.files["upfile"].filename:
            f = request.files["upfile"]; f.save(f"{p}/{f.filename}")
        elif request.form.get("newfile"):
            open(f"{p}/{request.form['newfile'].strip()}", "w").close()
        elif request.form.get("fname"):
            with open(f"{p}/{request.form['fname']}", "w") as f: f.write(request.form.get("fcode",""))
        return redirect(f"/srv/{sid}/files")
    if tab == "startup" and request.method == "POST":
        s["startup"] = request.form.get("startup", "python -u app.py"); save_db()
    nav = "".join([f'<a href="/srv/{sid}/{k}" class="{"act" if tab==k else ""}">{v}</a>' for k,v in [("console","Console"),("files","Files"),("net","Network"),("startup","Startup")]])
    if tab == "console":
        rlog = open(f"{p}/console.log").read() if os.path.exists(f"{p}/console.log") else ""
        main = f'''<div class="grid"><div><div style="margin-bottom:10px;display:flex;gap:8px"><a href="/act/{sid}/start" class="btn b-green">▶ Start</a><a href="/act/{sid}/restart" class="btn b-yel">↻ Restart</a><a href="/act/{sid}/stop" class="btn b-red">⏹ Stop</a></div>
        <div class="term-box"><div class="term-top"><span class="dot" style="background:#ef4444"></span><span class="dot" style="background:#f59e0b"></span><span class="dot" style="background:#10b981"></span><small style="color:#64748b;margin-left:6px;font-family:monospace">container@pterodactyl~</small></div>
        <div class="term">{s["logs"]}{rlog}</div><form method="POST" class="cmd"><span style="color:#38bdf8;font-family:monospace">$</span><input name="cmd" placeholder="Type a command..."><button class="btn b-blue" style="border-radius:0">Send</button></form></div></div><div>
        <div class="stat"><div class="stat-hd"><span>Address</span></div><b>{request.host}</b></div>
        <div class="stat"><div class="stat-hd"><span>Status</span></div><b>{"🟢 Online" if run else "🔴 Offline"}</b></div>
        <div class="stat"><div class="stat-hd"><span>CPU Load</span><span>{"3.2%" if run else "0%"} / {s["cpu"]}%</span></div><div class="bar"><i style="width:{"15%" if run else "0%"}"></i></div></div>
        <div class="stat"><div class="stat-hd"><span>Memory</span><span>{"68M" if run else "0M"} / {s["ram"]}M</span></div><div class="bar"><i style="width:{"25%" if run else "0%"}"></i></div></div>
        <div class="stat"><div class="stat-hd"><span>Disk Space</span><span>14M / {s["disk"]}M</span></div><div class="bar"><i style="width:8%"></i></div></div></div></div>'''
    elif tab == "files":
        ef = request.args.get("edit")
        if ef and os.path.exists(f"{p}/{ef}"):
            main = f'<div class="card"><b>Editing: {ef}</b><form method="POST"><input type="hidden" name="fname" value="{ef}"><textarea class="inp" style="height:240px;font-family:monospace" name="fcode">{open(f"{p}/{ef}").read()}</textarea><button class="btn b-green">Save File</button> <a href="/srv/{sid}/files" class="btn b-gray">Back</a></form></div>'
        else:
            fl = "".join([f'<div class="frow"><div style="display:flex;align-items:center;gap:10px"><input type="checkbox"><a href="/srv/{sid}/files?edit={f}" style="color:#38bdf8;text-decoration:none;font-weight:500">📄 {f}</a></div><div style="display:flex;gap:8px;align-items:center"><small style="color:#64748b">{os.path.getsize(p+"/"+f)} B</small><a href="/dl/{sid}/{f}" class="btn b-gray" style="padding:4px 8px">下載</a><a href="/del/{sid}/{f}" class="btn b-red" style="padding:4px 8px">刪除</a></div></div>' for f in os.listdir(p) if f!="console.log"])
            main = f'<div class="card"><div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;justify-content:space-between"><form method="POST" style="display:flex;gap:6px"><input class="inp" style="margin:0;width:160px" name="newfile" placeholder="New file (bot.py)" required><button class="btn b-green">+ Create</button></form><form method="POST" enctype="multipart/form-data" style="display:flex;gap:6px"><input type="file" name="upfile" style="font-size:12px;color:#94a3b8;width:160px"><button class="btn b-blue">Upload</button></form></div><div style="border:1px solid #334155;border-radius:6px">{fl}</div></div>'
    elif tab == "net":
        main = f'<div class="card"><small style="color:#94a3b8">PRIMARY ALLOCATION</small><h4>{request.host} (Port {s["port"]})</h4></div>'
    else:
        main = f'<div class="card"><form method="POST"><label style="color:#94a3b8;font-size:12px">STARTUP COMMAND</label><input class="inp" name="startup" value="{s["startup"]}"><button class="btn b-blue">Save Startup</button></form></div>'
    return render_template_string(UI, body=f'<div class="sub"><a href="/dash">← Servers</a>{nav}</div><div class="wrap"><h3 style="margin:0 0 14px">{s["name"]}</h3>{main}</div>')

@app.route("/act/<sid>/<c>")
def act(sid, c):
    s = next((x for x in SRVS if x["id"] == sid), None)
    if s and s.get("ok") and not s.get("ban"):
        p = f"containers/srv_{sid}"
        if sid in PROCS and PROCS[sid].poll() is None: PROCS[sid].terminate()
        if c in ["start","restart"]:
            PROCS[sid] = subprocess.Popen(s["startup"].split(), cwd=p, stdout=open(f"{p}/console.log","w"), stderr=subprocess.STDOUT)
            s["logs"] += f"[{datetime.now().strftime('%H:%M:%S')}] [Pterodactyl Daemon]: Server marked as running...\n"
        else: s["logs"] += f"[{datetime.now().strftime('%H:%M:%S')}] [Pterodactyl Daemon]: Server marked as offline...\n"
    return redirect(f"/srv/{sid}/console")

@app.route("/out")
def out():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
